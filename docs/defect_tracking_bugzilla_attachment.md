# Mozilla Bugzilla attachment adapter

The existing attachment preview and approval commands now also accept the hosted Mozilla Bugzilla provider. The existing 20 MiB file limit and reviewed evidence directory apply. The adapter encodes the approved bytes in base64 and sends them to the bug attachment endpoint. The receipt records the returned attachment ID. An uncertain outcome blocks repeat attempts in the same output directory.

Mocked tests cover the request body, successful receipt, uncertain response and repeat prevention. No live service was contacted. Other Bugzilla installations, Azure, GitLab, GitHub and Linear attachments are not supported by this update. Keep external providers disabled until authorized sandbox validation. The existing local approval is not authenticated authorization.
