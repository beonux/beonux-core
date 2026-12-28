//! The installation, from the first question to the recovery key.

use crate::disk::{self, Disk};
use crate::keyboard::{self, Keyboard};
use crate::options::Options;
use crate::plan::{self, call, Call};
use crate::secret::{self, Secret};
use crate::source::{self, Source};
use crate::system::System;
use crate::words;

/// How often a person may try an answer again.
const TRIES: usize = 5;

/// The disks and partitions there are now.
fn disks<S: System>(sys: &mut S) -> Result<Vec<Disk>, String> {
    let mut list = call("lsblk");
    list.words.extend(disk::LIST.map(String::from));
    Ok(disk::parse(&sys.run(&list)?))
}

/// The system that is running, once the kernel has read all of it.
fn running<S: System>(sys: &mut S) -> Result<Source, String> {
    let hash = source::hash(&sys.read("/proc/cmdline")?)?;
    let start = sys.run(&call("bootctl --print-esp-path"))?;
    let name = source::name(&sys.run(&call("bootctl --print-stub-path"))?)?;
    sys.say("Checking this copy of Beonux. This takes a minute or two.");
    sys.run(&plan::read_all())
        .map_err(|e| format!("This copy of Beonux is damaged. Write the USB key again. {e}"))?;
    Ok(Source {
        hash,
        start: start.trim().into(),
        name,
    })
}

/// The disk of the options, or the one a person names.
fn pick<S: System>(sys: &mut S, want: &Options) -> Result<Disk, String> {
    let all = disks(sys)?;
    if let Some(path) = &want.disk {
        return disk::choose(&all, path).cloned();
    }
    let usable = disk::usable(&all);
    if usable.is_empty() {
        return Err("No disk here can take Beonux. It needs 30 GB and must not be in use.".into());
    }
    sys.say("These disks can take Beonux:");
    for d in usable {
        sys.say(&format!(
            "  {}  {}  {}",
            d.path,
            disk::size(d.bytes),
            d.model
        ));
    }
    let path = sys.ask("Which one?")?;
    disk::choose(&all, path.trim()).cloned()
}

/// The keyboard, from the options or a person.
fn keyboard<S: System>(sys: &mut S, want: &Options) -> Result<Keyboard, String> {
    if let Some(name) = &want.keyboard {
        return keyboard::named(name).ok_or_else(|| format!("There is no keyboard {name}."));
    }
    for _ in 0..TRIES {
        let name =
            sys.ask("Which keyboard do you have? Its short name, such as us, gb, fr or de:")?;
        if let Some(found) = keyboard::named(name.trim()) {
            sys.ask("Type some letters to see that they come out right, then press Return:")?;
            return Ok(found);
        }
        sys.say("There is no keyboard of that name.");
    }
    Err("No keyboard was chosen. Nothing was changed.".into())
}

/// Ask without showing what is typed.
fn hidden<S: System>(sys: &mut S, question: &str) -> Result<String, String> {
    let hush = |on: &str| Call {
        words: ["stty", "--file=/dev/tty", on].map(String::from).into(),
        input: None,
    };
    sys.run(&hush("-echo"))?;
    let answer = sys.ask(question);
    sys.run(&hush("echo"))?;
    sys.say("");
    answer
}

/// Ask for the passphrase, twice.
fn passphrase<S: System>(sys: &mut S) -> Result<Secret, String> {
    sys.say("Choose a passphrase. This computer asks for it at every start.");
    for _ in 0..TRIES {
        let first = hidden(sys, "Passphrase:")?;
        let again = hidden(sys, "Again:")?;
        match secret::check(&first, &again) {
            Ok(pass) => return Ok(pass),
            Err(why) => sys.say(&why),
        }
    }
    Err("No passphrase was chosen. Nothing was changed.".into())
}

/// Show the recovery key until a person has typed it once.
fn keep<S: System>(sys: &mut S, key: &Secret) -> Result<(), String> {
    sys.say("Write this recovery key on paper. It opens the disk if you forget the passphrase:");
    for _ in 0..TRIES {
        sys.say(&format!("\n  {}\n", key.reveal()));
        if key.is_typed(&sys.ask("Type it to show that you have it:")?) {
            return Ok(());
        }
        sys.say("That is not the same. Please look again.");
    }
    Err(
        "Beonux is installed and the passphrase opens it, but the recovery key was not confirmed."
            .into(),
    )
}

/// Copy the running system to the disk. Nothing writes to the start files of
/// the key meanwhile, and whatever happens they can be written to afterwards.
fn copy<S: System>(sys: &mut S, system: &Source, target: &str) -> Result<(), String> {
    let fresh = sys.read("/proc/sys/kernel/random/uuid")?;
    for step in plan::writable(system, false) {
        sys.run(&step)?;
    }
    let copied = sys.run(&plan::divide(target));
    for step in plan::writable(system, true) {
        sys.run(&step)?;
    }
    copied?;
    for step in plan::number(target, &fresh) {
        sys.run(&step)?;
    }
    Ok(())
}

/// Everything after the last question that can still say no.
fn change<S: System>(
    sys: &mut S,
    system: &Source,
    target: &str,
    keys: &Keyboard,
    pass: &Secret,
) -> Result<Secret, String> {
    sys.say("Writing Beonux to the disk. This takes some minutes.");
    copy(sys, system, target)?;
    let table = sys.run(&call(&format!("sfdisk --dump {target}")))?;
    let root = disk::root(&table, target)?;
    let start = keyboard::partition(&table, target)?;
    sys.say("Checking what was written.");
    let compare = plan::compare(system, &table, target)
        .ok_or("The disk does not hold the system that was copied.")?;
    sys.run(&compare)?;
    sys.say("Encrypting the part for your files.");
    let locale = sys.read("/etc/locale.conf").ok();
    let locale = locale.and_then(|file| words::kept(&file));
    let steps = plan::start(&start, system, &keys.start)
        .into_iter()
        .chain(plan::encrypt(&root, pass, &keys.desktop, locale.as_deref()));
    for step in steps {
        sys.run(&step)?;
    }
    let key = sys.run(&plan::recovery(&root, pass))?;
    sys.run(&call("sync"))?;
    Ok(Secret::new(key.trim()))
}

/// Put Beonux on a disk.
///
/// # Errors
///
/// What went wrong, in words for a person. Before the disk is written it
/// says that nothing was changed.
pub fn install<S: System>(sys: &mut S, want: &Options) -> Result<(), String> {
    let done = steps(sys, want);
    if done.is_err() {
        // What was never opened cannot be closed, and that is fine.
        plan::tidy().iter().for_each(|step| drop(sys.run(step)));
    }
    done
}

/// A disk that was only partly written does not start.
fn half(why: String) -> String {
    format!("{why}\nThe disk is not ready. Please start the installation again.")
}

fn steps<S: System>(sys: &mut S, want: &Options) -> Result<(), String> {
    let start = sys
        .read("/sys/firmware/efi/fw_platform_size")
        .unwrap_or_default();
    if start.trim() != "64" {
        return Err("Start the USB key in UEFI mode, then try again. Nothing was changed.".into());
    }
    let system = running(sys)?;
    let target = pick(sys, want)?;
    sys.say(&format!(
        "{} is ready for {} ({}, {}).",
        system.name,
        target.path,
        target.model,
        disk::size(target.bytes)
    ));
    if want.dry_run {
        sys.run(&plan::clear())?;
        sys.say("This was a trial. Nothing was changed.");
        return Ok(());
    }
    let keys = keyboard(sys, want)?;
    let pass = passphrase(sys)?;
    sys.say(&format!("Everything on {} will be erased.", target.path));
    if sys.ask("Type ERASE to go on:")? != "ERASE" {
        return Err("Nothing was changed.".into());
    }
    // A disk can come into use, or be another one, while a person reads.
    let again = disks(sys)?;
    if *disk::choose(&again, &target.path)? != target {
        return Err(
            "The disks have changed. Nothing was changed on them; please start again.".into(),
        );
    }
    let key = change(sys, &system, &target.path, &keys, &pass).map_err(half)?;
    keep(sys, &key)?;
    sys.say("Beonux is installed. Take the USB key out and start the computer again.");
    Ok(())
}

#[cfg(test)]
#[path = "install_tests.rs"]
mod tests;
