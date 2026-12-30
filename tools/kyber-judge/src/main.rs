// SPDX-License-Identifier: MIT OR Apache-2.0
//! One side of an ML-KEM-768 exchange, made by kyberlib.
//!
//! The other side is the OpenSSL of the image. Both are written apart from
//! each other, so if they agree on a secret, both follow FIPS 203. The caller
//! gives the random numbers, all values are hexadecimal, and the keys are
//! thrown away: this program protects nothing.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use kyberlib::{KemCore, MlKem768, MlKem768Ciphertext, MlKem768EncapKey};
use std::process::ExitCode;

const USAGE: &str = "usage: kyber-judge key SEED | seal PUBLIC SEED | open SEED SEALED";

fn main() -> ExitCode {
    let words: Vec<String> = std::env::args().skip(1).collect();
    match answer(&words) {
        Ok(text) => {
            println!("{text}");
            ExitCode::SUCCESS
        }
        Err(text) => {
            eprintln!("kyber-judge: {text}");
            ExitCode::FAILURE
        }
    }
}

/// `key` gives a public key, `seal` a sealed secret and the secret, `open` the secret.
fn answer(words: &[String]) -> Result<String, String> {
    let words: Vec<&str> = words.iter().map(String::as_str).collect();
    match words[..] {
        ["key", seed] => Ok(hex(pair(seed)?.1.as_bytes())),
        ["seal", public, seed] => {
            let public = MlKem768EncapKey::try_from_slice(&bytes(public)?).map_err(wrong)?;
            let (sealed, secret) = public.encapsulate_from_seed(&sized(seed)?).map_err(wrong)?;
            Ok(format!(
                "{} {}",
                hex(sealed.as_bytes()),
                hex(secret.as_bytes())
            ))
        }
        ["open", seed, sealed] => {
            let sealed = MlKem768Ciphertext::try_from_slice(&bytes(sealed)?).map_err(wrong)?;
            Ok(hex(pair(seed)?.0.decapsulate(&sealed).as_bytes()))
        }
        _ => Err(USAGE.to_owned()),
    }
}

type Pair = (<MlKem768 as KemCore>::DecapsulationKey, MlKem768EncapKey);

fn pair(seed: &str) -> Result<Pair, String> {
    let seed: [u8; 64] = sized(seed)?;
    let half = |at: usize| std::array::from_fn(|place| seed[at + place]);
    MlKem768::generate_from_seed(&half(0), &half(32)).map_err(wrong)
}

fn wrong(error: kyberlib::KyberLibError) -> String {
    format!("{error:?}")
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn bytes(text: &str) -> Result<Vec<u8>, String> {
    let digits: Option<Vec<u8>> = text
        .chars()
        .map(|digit| digit.to_digit(16).map(|value| value as u8))
        .collect();
    match digits {
        Some(digits) if digits.len() % 2 == 0 => {
            Ok(digits.chunks(2).map(|two| two[0] << 4 | two[1]).collect())
        }
        _ => Err("this is not hexadecimal".to_owned()),
    }
}

fn sized<const N: usize>(text: &str) -> Result<[u8; N], String> {
    <[u8; N]>::try_from(bytes(text)?).map_err(|_| format!("{N} bytes are needed"))
}
