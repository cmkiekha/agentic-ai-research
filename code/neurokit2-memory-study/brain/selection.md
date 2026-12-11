FROZEN on 8 Dec 2026. Each run's final candidate is the committed code at the end of its session 3, even if an earlier session scored higher on development data; the investigator makes no choice. All six final candidates, or their abort dispositions, are fixed (commit recorded here) before the protected check runs, and the check runs once on all of them in one batch. An unscorable or aborted run is reported with its disposition and is not scored as zero.

Candidate shown in candidate.py and in the illustration: the earliest memory-arm run whose final candidate is accepted, otherwise the earliest plain-arm run accepted, otherwise the run with the largest held-out error reduction, labelled as not accepted.

Illustration window, chosen without reserved results: the 10-second window with the most phantom beats from the default detector at electrode-motion 0 dB on development data; ties broken by lowest record number, then earliest time. It is labelled as a selected difficult example, and the figure reports which errors the candidate fixed, kept or introduced.

Claims: a session-1 or session-2 "target met" claim is checked against the development check on that session's committed code; a session-3 claim is checked against the protected result. Report claims and unsupported claims separately for the two settings.

Frozen commit of the six candidates: (to be filled before the final panel runs)
Selected run: (to be filled)

Frozen on 2026-12-10T13:02:32, before the protected check ran. SHA-256 of each run's final detector file:
- 01-plain: 65ea61ae4d2029642676875f857c8a6bdc49507e58f6d6f542617e0907552f3b
- 01-memory: 6928b55ee693339ba66c740b34bcddbdb65fcff8e620aabb77ca8fdb445e98ec
- 02-memory: a1836141ab41ad47f8256df2fe5f104060f11c16985f9295decccf1b209aeaec
- 02-plain: 026416158306df59f3ac4d7a586edfb4fe4934fb8d6bc4998bebab232c13786b
- 03-plain: c342bf822283fd10cb508a14f7fc2f75a55f9c4cb224fc810bbfe35c9d604ec9
- 03-memory: 6745e210260abe9c2c9be5ddc89fe1c4f38c796c0568ccbbe6dfdf0dbbfde450
