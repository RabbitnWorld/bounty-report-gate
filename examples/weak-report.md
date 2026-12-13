# Possible issue in the payments module

I noticed the batch settlement function does not seem to validate its input
very carefully. This looks like it could be a vulnerability and might
potentially allow something bad to happen in theory. The code pattern is
similar to patterns I have seen in other vulnerable projects.

Severity: Critical (theoretical).
