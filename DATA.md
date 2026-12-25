# Data attribution and reproduction

Raibek, [GitHub psf/requests repo issues with comments](https://huggingface.co/datasets/Raibek/requests-github-issues/tree/c2a2325c4c1bb181a4a57ec039b2148bfa953040), via Hugging Face. Original discussions by [Requests contributors](https://github.com/psf/requests/issues). The dataset card lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The project's MIT license covers original code only. Respect contributors' rights and privacy. Keep the downloaded snapshot private, including user records and comments.

Run python dataset.py to fetch the pinned train parquet file. dataset.py records the full URL, revision and SHA-256. We make our own split from this file. No raw records or fitted weights ship here.

Of 6,528 records, 3,974 lack pull request metadata. Keep rows matching exactly one target label, ignoring unrelated labels. Bug maps to bug, Feature Request to feature and Question/Not a bug to question_or_nonbug. Only title words enter the classifier. Lowercase, extract word tokens of length two or more, strip common category words, drop empty results and discard all repeated normalized titles before splitting. Final counts are 129, 81 and 43 respectively. Natural hints and edited titles can remain.
