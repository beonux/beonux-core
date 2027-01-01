//! The installation, from the first question to the recovery key.

use crate::disk::{self, Disk};
use crate::keyboard::{self, Keyboard};
use crate::options::Options;
use crate::plan::{self, call};
use crate::secret::{self, Secret};
use crate::source::{self, Source};
use crate::system::{terminal, System};
use crate::words;

/// What stands before the recovery key when the unit says it.
pub const KEY: &str = "key ";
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
    let found = source(sys)?;
    sys.say("Checking this copy of Beonux. This takes a minute or two.");
    sys.run(&plan::read_all())
        .map_err(|e| format!("This copy of Beonux is damaged. Write the USB stick again. {e}"))?;
    Ok(found)
}

/// Where the system that is running comes from.
fn source<S: System>(sys: &mut S) -> Result<Source, String> {
    let hash = source::hash(&sys.read("/proc/cmdline")?)?;
    let start = sys.run(&call("bootctl --print-esp-path"))?;
    let name = source::name(&sys.run(&call("bootctl --print-stub-path"))?)?;
    Ok(Source {
        hash,
        start: start.trim().into(),
        name,
    })
}

/// The disk of the options, or the one a person names, and how to describe it.
fn pick<S: System>(sys: &mut S, want: &Options) -> Result<(Disk, String), String> {
    let all = disks(sys)?;
    let found = match &want.disk {
        Some(path) => disk::choose(&all, path)?.clone(),
        None => one_of(sys, &all)?,
    };
    let about = [disk::marks(&all, &found), disk::size(found.bytes)].join(", ");
    Ok((found, about.trim_start_matches(", ").into()))
}

/// The disk that a person names, or the only one. That one is asked about too
/// when it hangs outside: the one inside may be missing, and this one may hold
/// a backup.
fn one_of<S: System>(sys: &mut S, all: &[Disk]) -> Result<Disk, String> {
    let usable = disk::usable(all);
    match usable[..] {
        [] => {
            return Err(
                "No disk here can take Beonux. It needs 30 GB and must not be in use.".into(),
            )
        }
        [only] if !only.is_outside() => return Ok(only.clone()),
        _ => sys.say("These disks can take Beonux:"),
    }
    chosen(sys, all, &usable)
}

/// The one of the `usable` disks that a person names by its number.
fn chosen<S: System>(sys: &mut S, all: &[Disk], usable: &[&Disk]) -> Result<Disk, String> {
    for (number, d) in (1..).zip(usable) {
        let (size, marks) = (disk::size(d.bytes), disk::marks(all, d));
        let row = format!("  {number}  {}  {size}  {marks}", d.path);
        sys.say(row.trim_end());
    }
    for _ in 0..TRIES {
        let answer = sys.ask("Which one? Type its number:")?;
        let is = |number: usize, d: &Disk| {
            answer.trim() == number.to_string() || answer.trim() == d.path
        };
        if let Some((_, found)) = (1..).zip(usable).find(|(number, d)| is(*number, d)) {
            return Ok((*found).clone());
        }
        sys.say("There is no disk of that number.");
    }
    Err("No disk was chosen. Nothing was changed.".into())
}

/// The keyboard, from the options or a person. The running system uses it from
/// here on, so the passphrase is typed on the keys that will open the disk.
fn keyboard<S: System>(sys: &mut S, want: &Options) -> Result<Keyboard, String> {
    if let Some(name) = &want.keyboard {
        let found = keyboard::named(name).ok_or_else(|| format!("There is no keyboard {name}."))?;
        sys.run(&plan::type_with(&found.desktop))?;
        return Ok(found);
    }
    for _ in 0..TRIES {
        let name =
            sys.ask("Which keyboard do you have? Its short name, such as us, gb, fr or de:")?;
        let Some(found) = keyboard::named(name.trim()) else {
            sys.say("There is no keyboard of that name.");
            continue;
        };
        sys.run(&plan::type_with(&found.desktop))?;
        sys.ask("Type some letters, also y, z, a and q, then press Return:")?;
        let said = sys.ask("If they came out right, press Return. If not, type no:")?;
        // Many people type a yes, though only Return is asked for.
        if ["", "y", "yes", "o", "oui"].contains(&said.trim().to_lowercase().as_str()) {
            return Ok(found);
        }
        sys.say("Then choose another keyboard.");
    }
    Err("No keyboard was chosen. Nothing was changed.".into())
}

/// Ask without showing what is typed.
fn hidden<S: System>(sys: &mut S, question: &str) -> Result<String, String> {
    sys.run(&terminal("-echo"))?;
    let answer = sys.ask(question);
    sys.run(&terminal("echo"))?;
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

/// The disk is ready, but the last question has no answer.
const UNCONFIRMED: &str =
    "Beonux is installed and the passphrase opens it, but the recovery key was not confirmed.";

/// Show the recovery key until a person has typed it once.
fn keep<S: System>(sys: &mut S, key: &Secret) -> Result<(), String> {
    sys.say("Write this recovery key on paper. It opens the disk if you forget the passphrase:");
    for _ in 0..TRIES {
        sys.say(&format!("\n  {}\n", key.reveal()));
        let answer = sys.ask("Type it to show that you have it:");
        if key.is_typed(&answer.map_err(|_| UNCONFIRMED)?) {
            return Ok(());
        }
        sys.say("That is not the same. Please look again.");
    }
    Err(UNCONFIRMED.into())
}

/// Make sure that the kernel lets go of the disk at `path`. Only a clear no
/// counts: one that cannot be asked was looked at with [`disk::choose`].
fn released<S: System>(sys: &mut S, path: &str) -> Result<(), String> {
    let [look, settle] = plan::look(path);
    let busy = |why: &String| why.contains("busy");
    if sys.run(&look).is_err_and(|why| busy(&why)) {
        return Err(disk::refused(path, disk::IN_USE));
    }
    drop(sys.run(&settle));
    Ok(())
}

/// A disk came, went or changed its place.
const CHANGED: &str = "The disks have changed. Nothing was changed on them; please start again.";

/// Copy the running system to the disk. Nothing writes to the start files of
/// the key meanwhile. They can be written to again afterwards, if the key lets
/// them: that is for its next start and does not matter to the disk.
fn copy<S: System>(sys: &mut S, system: &Source, target: &str) -> Result<(), String> {
    let fresh = sys.read("/proc/sys/kernel/random/uuid")?;
    for step in plan::writable(system, false) {
        sys.run(&step)?;
    }
    let copied = sys.run(&plan::divide(target));
    for step in plan::writable(system, true) {
        drop(sys.run(&step));
    }
    copied?;
    for step in plan::number(target, &fresh) {
        sys.run(&step)?;
    }
    Ok(())
}

/// Everything that changes the disk.
fn change<S: System>(
    sys: &mut S,
    target: &str,
    keys: &Keyboard,
    pass: &Secret,
) -> Result<Secret, String> {
    let system = &source(sys)?;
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
    // The question for the passphrase speaks this language too.
    let first = keys.start.clone() + locale.as_deref().unwrap_or_default();
    let steps = plan::start(&start, system, &first)
        .into_iter()
        .chain(plan::encrypt(&root, pass, &keys.desktop, locale.as_deref()));
    for step in steps {
        sys.run(&step)?;
    }
    let key = sys.run(&plan::recovery(&root, pass))?;
    sys.run(&call("sync"))?;
    sys.run(&plan::mark(true))?;
    Ok(Secret::new(key.trim()))
}

/// The part of the unit: write the disk as `asked`, which is the disk, what it
/// is told by, the keyboard and the passphrase, each on its line. It says the
/// recovery key last.
///
/// # Errors
///
/// What went wrong. Nothing stays open then.
pub fn write<S: System>(sys: &mut S, asked: &str) -> Result<(), String> {
    let mut lines = asked.lines();
    let mut next = || lines.next().unwrap_or_default();
    let (target, identity) = (next(), next());
    let (keys, pass) = (next(), Secret::new(next()));
    let keys = keyboard::named(keys).ok_or("There is nothing to write.")?;
    // The last look before the first change, for a path can change its disk.
    if disk::choose(&disks(sys)?, target)?.identity() != identity {
        return Err(CHANGED.into());
    }
    let done = change(sys, target, &keys, &pass);
    if done.is_err() {
        // What was never opened cannot be closed, and that is fine.
        plan::tidy().iter().for_each(|step| drop(sys.run(step)));
    }
    sys.say(&format!("{KEY}{}", done?.reveal()));
    Ok(())
}

/// Change the disk while Control and C is no more than two keys: the disk is
/// erased by then, and one that is written in part starts no computer. A
/// terminal that cannot be told so does not stop the installation.
fn unstopped<S: System>(
    sys: &mut S,
    work: impl FnOnce(&mut S) -> Result<String, String>,
) -> Result<String, String> {
    drop(sys.run(&terminal("-isig -echo")));
    let done = work(sys);
    drop(sys.run(&terminal("isig echo")));
    done
}

/// Put Beonux on a disk.
///
/// # Errors
///
/// What went wrong, in words for a person. Before the disk is written it
/// says that nothing was changed.
pub fn install<S: System>(sys: &mut S, want: &Options) -> Result<(), String> {
    if sys.run(&call("id --user"))?.trim() != "0" {
        return Err("Only an administrator can install Beonux. Open Install Beonux from the launcher, or put sudo before the command. Nothing was changed.".into());
    }
    if sys.run(&plan::writes_now()).is_ok() {
        return Err(
            "Beonux is still being written to a disk. Wait some minutes, then try again.".into(),
        );
    }
    steps(sys, want)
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
        return Err(
            "Start the USB stick in UEFI mode, then try again. Nothing was changed.".into(),
        );
    }
    let system = running(sys)?;
    let (target, about) = pick(sys, want)?;
    sys.say(&format!(
        "{} is ready for {} ({about}).",
        system.name, target.path
    ));
    if want.dry_run {
        sys.run(&plan::clear())?;
        sys.say("This was a trial. Nothing was changed.");
        return Ok(());
    }
    let keys = keyboard(sys, want)?;
    let pass = passphrase(sys)?;
    sys.say(&format!(
        "Everything on {} ({about}) will be erased.",
        target.path
    ));
    // The word is understood in every language that the question has.
    let word = sys.ask("Type ERASE to go on:")?;
    if !["ERASE", "EFFACER"].contains(&word.trim()) {
        return Err("Nothing was changed.".into());
    }
    // A disk can come into use, or be another one, while a person reads.
    let again = disks(sys)?;
    if *disk::choose(&again, &target.path)? != target {
        return Err(CHANGED.into());
    }
    released(sys, &target.path)?;
    sys.run(&plan::mark(false))?;
    sys.say("Writing Beonux to the disk. This takes some minutes and cannot be stopped. Keep this window open: it shows the recovery key at the end.");
    let identity = target.identity();
    let asked = [&target.path, &identity, &keys.name, pass.reveal()];
    let asked = Secret::new(&asked.join("\n"));
    let key = unstopped(sys, |sys| sys.watch(&plan::write(&asked), KEY)).map_err(half)?;
    keep(sys, &Secret::new(&key))?;
    // The mark is for a key that nobody has on paper.
    drop(sys.run(&plan::mark(false)));
    sys.say("Beonux is installed. Take the USB stick out and start the computer again.");
    Ok(())
}

#[cfg(test)]
#[path = "install_tests.rs"]
mod tests;
