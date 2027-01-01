# Known faults are repaired before the release

- Status: Accepted
- Date: 2027-01-01
- Plan: D313, D314, D315, D316

## Context

On the last evening several small faults had been moved to 0.0.2, to keep the hour of the release. The image took the newest packages of Arch and CachyOS at each build, so two images of one commit differed. An earlier decision had NVIDIA in 0.0.1, and nobody had ever tried the driver on such a card.

## Decision

- **Faults.** Every known fault that code can repair is repaired in 0.0.1, in every repository of Beonux. New features stay out.
- **The hour.** Quality goes before the hour. The image is frozen when the repairs have passed all tests. The test with the USB key and the signing move with it.
- **Packages.** An image is built from packages that the repository names with their sums. Work begins now, and a score of 8 in every category stays the condition of the release.
- **NVIDIA.** The driver is not in 0.0.1, and the website and the list of computers say so. This takes the place of D145 and of the last sentence of D150.

## Consequences

- A fault that needs a real computer, a person outside or another project is named, with what it waits for.
- The repairs are collected, and several go into one image, so that the tests of an image run on what is released.
- The build keeps the package files of an image beside it for 90 days. Who wants to build a release again after that needs the files that were kept with it.
- A person with an NVIDIA card reads before the download that it is not supported yet.

## Evidence

The owner's answers by form, 2027-01-01, about 00:53: "Yes, everywhere (Recommended)", "Quality, later that day (Recommended)", "Freeze the packages now (Recommended)" and "Leave it out, say so (Recommended)".
