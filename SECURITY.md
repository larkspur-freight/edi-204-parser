# Security policy

## Supported versions

Security fixes go into the newest minor release. Older minor releases are not patched; upgrade to the newest.

## Reporting a vulnerability

Please do not open a public issue for a vulnerability. Use GitHub's private vulnerability reporting: open the **Security** tab of this repository, choose **Report a vulnerability** and describe the input that causes the problem. A tender that triggers it, with every name, address and reference number replaced, helps most.

We acknowledge a report within 3 working days and say within 10 working days whether we treat it as a vulnerability. Fixes are released as a patch version, and a security advisory is published once the fix is out. Reporters are credited in it unless they ask us not to be.

## What counts

The parser reads files from senders the caller may not control. These count as vulnerabilities: an exception other than `EdiError` on malformed input, memory or time that grows far beyond the size of the file, and any way to make `parse` return data that is not in the file. A wrong result on a valid file is an ordinary bug; open an issue for it.

## Advisories

Fixed vulnerabilities are listed here on the day their advisory is published. The advisory for 1.3.1 is due on Fri 25 Dec, two days after the release.

- **1.3.1** (advisory published Fri 25 Dec 2026). 1.0.0 to 1.3.0: an AT8 weight that is not a number raised `ValueError` instead of `EdiError`, a weight of `nan` or `inf` was accepted, and an ISA segment that declares a letter, a digit or a space as its separator or terminator (or one character for both) was not refused. A service that catches only `EdiError`, as the README describes, stops on one bad tender. Fixed in 1.3.1, released Wed 23 Dec 2026. Priya Raghunathan reported it privately on Fri 18 Dec and is credited in the advisory.
