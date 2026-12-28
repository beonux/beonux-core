//! The installation, from the first question to the recovery key.

use crate::computer;
use crate::disk::{self, Disk};
use crate::keyboard;
use crate::manifest::{self, Image};
use crate::options::Options;
use crate::plan::{self, call, Call};
use crate::secret::{self, Secret};
use crate::system::System;
use beonux_decisions::is_signed_image;

/// How often a person may try an answer again.
const TRIES: usize = 5;

/// The disks and partitions there are now.
fn disks<S: System>(sys: &mut S) -> Result<Vec<Disk>, String> {
    let mut list = call("lsblk");
    list.words.extend(disk::LIST.map(String::from));
    Ok(disk::parse(&sys.run(&list)?))
}

/// The image of this folder, once the signature and the checksum are right.
fn verified<S: System>(sys: &mut S, want: &Options) -> Result<Image, String> {
    let (list, ring) = (
        format!("{}/SHA256SUMS", want.images),
        format!("{}/key", plan::WORK),
    );
    let key = |step: &str| Call {
        words: vec![
            "gpg".into(),
            "--batch".into(),
            "--yes".into(),
            format!("--homedir={}", plan::WORK),
            step.into(),
        ],
        input: None,
    };
    sys.run(&call(&format!("mkdir --parents --mode=700 {}", plan::WORK)))?;
    let mut ready = key("--dearmor");
    ready.words.splice(4..4, ["--output".into(), ring.clone()]);
    ready.words.push(want.key.clone());
    sys.run(&ready)
        .map_err(|e| format!("The release key cannot be read. {e}"))?;
    let check = ["gpgv", "--keyring", &ring, &format!("{list}.asc"), &list].map(String::from);
    let signed = sys.run(&Call {
        words: check.into(),
        input: None,
    });
    if let Err(e) = &signed {
        return Err(format!("The list of images is not signed by Beonux. {e}"));
    }
    let image = manifest::select(&sys.read(&list)?, &want.profile)?;
    let words = [
        "sha256sum",
        "--",
        &format!("{}/{}", want.images, image.name),
    ]
    .map(String::from);
    let said = sys.run(&Call {
        words: words.into(),
        input: None,
    })?;
    // A name with a backslash would begin with one; ours never has it.
    let found = said.split_whitespace().next().and_then(manifest::checksum);
    let (listed, found) = (image.sum, found.unwrap_or_default());
    if is_signed_image(
        signed.is_ok(),
        image.entries,
        listed.0,
        listed.1,
        found.0,
        found.1,
    ) {
        return Ok(image);
    }
    Err(if image.entries == 1 {
        format!("{} is damaged. Copy it again.", image.name)
    } else {
        format!("The list names more than one image for {}.", want.profile)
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

/// The layout for the question at every start, from the options or a person.
fn keyboard<S: System>(sys: &mut S, want: &Options) -> Result<&'static str, String> {
    if let Some(name) = &want.keyboard {
        return keyboard::layout(name).ok_or_else(|| format!("There is no keyboard {name}."));
    }
    for _ in 0..TRIES {
        let name =
            sys.ask("Which keyboard do you have? Its short name, such as us, gb, fr or de:")?;
        if let Some(layout) = keyboard::layout(name.trim()) {
            sys.ask("Type some letters to see that they come out right, then press Return:")?;
            return Ok(layout);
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

/// Everything after the last question that can still say no.
fn change<S: System>(
    sys: &mut S,
    image: &str,
    target: &str,
    layout: &str,
    pass: &Secret,
) -> Result<Secret, String> {
    sys.say("Writing Beonux to the disk. This takes some minutes.");
    sys.write(image, target)?;
    sys.run(&call(&format!("partx --update {target}")))?;
    sys.run(&call("udevadm settle"))?;
    let table = sys.run(&call(&format!("sfdisk --dump {target}")))?;
    let root = disk::root(&table, target)?;
    let start = keyboard::partition(&table, target)?;
    sys.say("Encrypting the part for your files.");
    let steps = plan::keyboard(&start, layout)
        .into_iter()
        .chain(plan::grow(target, root.number))
        .chain(plan::encrypt(&root.path, pass));
    for step in steps {
        sys.run(&step)?;
    }
    let key = sys.run(&plan::recovery(&root.path, pass))?;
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
    computer::runs(&sys.read("/proc/cpuinfo")?, &want.profile)?;
    sys.say("Checking the image.");
    let image = verified(sys, want)?;
    let target = pick(sys, want)?;
    sys.say(&format!(
        "{} is ready for {} ({}, {}).",
        image.name,
        target.path,
        target.model,
        disk::size(target.bytes)
    ));
    if want.dry_run {
        sys.run(&plan::clear())?;
        sys.say("This was a trial. Nothing was changed.");
        return Ok(());
    }
    let layout = keyboard(sys, want)?;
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
    let key = change(
        sys,
        &format!("{}/{}", want.images, image.name),
        &target.path,
        layout,
        &pass,
    )
    .map_err(half)?;
    keep(sys, &key)?;
    sys.say("Beonux is installed. Take the USB key out and start the computer again.");
    Ok(())
}

#[cfg(test)]
#[path = "install_tests.rs"]
mod tests;
