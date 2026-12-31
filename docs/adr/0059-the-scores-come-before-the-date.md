# The scores come before the date

- Status: Accepted
- Date: 2026-12-31
- Plan: D276, D277, D278, D279

## Context

0.0.1 was planned for 1 January 2027. On the morning of 31 December the repositories did not have 8 in every category ([0056](0056-every-repository-reaches-eight.md)). The rule for releases was not clear either: the standard asks for a release, and there cannot be one before the first.

## Decision

- 0.0.1 waits until every repository has 8 in all eight categories, also after 1 January. The owner says when it goes out (D137).
- Category 4, releases, is judged as the standard says: 8 is possible before the first release when the whole way is automatic and rehearsed up to its last step. Another session gives the score.
- Podman and Distrobox stay in the image for now. They leave it once Beonux can add them with one click.
- The two pictures whose maker nobody knew are out of the image.
- Two files of the public font Inter 4.1, fixed by their checksums, are read when Beonux Sans is built and tested. The test holds the two fonts to the same widths, so that a text keeps its lines.
- The dotfiles for everybody come with 0.0.1 in version 0.2.585.

## Consequences

- There is no date to announce.
- The image keeps two programs that nobody in it uses yet.

## Evidence

The owner answered the first five in forms on 2026-12-31. The version of the dotfiles was told by the session that owns them, as the owner's word.
