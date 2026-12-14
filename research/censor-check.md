# Post hoc cap diagnostic

The first 96 responses are frozen. Only two complete blocks passed. Before proposing a fresh trial, test whether a longer common budget could plausibly alleviate the observed censoring.

Replay just the 25 capped calls from their original seed and prompt once, changing only the maximum generation length to 256. This is a conditional diagnostic on selected failures. Do not combine these outputs with the pilot or feed them to the classifier. Confirm the decoded 64-token prefix against the stored response and count EOS by 128 and 256. Do not score a mismatch as recovered. Report counts and remaining affected blocks. No claims about accuracy or general recovery. Cap at 25 local calls, 6,400 generated tokens and $0. Preserve original data read-only. If caps persist, investigate task constraints and failure handling before further collection.
