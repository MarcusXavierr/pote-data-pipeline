---
status: accepted
date: 2026-12-24
decision-makers: Marcus Xavier
---

# Commit the dataset to the frontend repository

## Context and Problem Statement

The pipeline and the app live in separate repositories. The app is a static site on S3 and CloudFront, and searches the dataset in memory in the browser. How does a new version of the dataset get from here to the user?

## Decision Drivers

* The app and the dataset must match: a new column or swatch needs code that knows it.
* The dataset changes a few times a year, not every day.
* One person maintains both repositories.
* The file is small: even with the whole USDA it would be about 950 KB, or 205 KB with gzip.

## Considered Options

* One JSON file committed to the frontend repository
* A GitHub Release here, downloaded by the frontend build
* An upload from the pipeline straight to the site's S3 bucket

## Decision Outcome

Chosen option: "One JSON file committed to the frontend repository", because it needs no new infrastructure, and the app's own tests run against the exact data that goes live.

JSON is the only output. SQLite waits for something that reads it, such as a mobile app.

### Consequences

* Good, because the diff in the app's pull request shows which foods changed, since each food is on its own line.
* Good, because going back to the previous dataset is a `git revert`.
* Bad, because the data exists in two repositories, and someone can edit the copy by hand. The next version would erase that edit.
* Bad, because copying is a manual step, and nothing warns that the app is using an old version.
* Bad, because fixing one typo in a food name requires a deploy of the app.

### Confirmation

A change to the file in `../pote` always matches a build of this repository. The build compares the new ids with the file the app uses today, and fails if one is missing.

## Pros and Cons of the Options

### One JSON file committed to the frontend repository

* Good, because the app builds and tests without the network.
* Neutral, because each version adds the whole file to the app's git history, which is acceptable at this size and frequency.

### A GitHub Release here, downloaded by the frontend build

* Good, because the data lives in one place, and the app pins a version and a checksum.
* Bad, because it needs a release workflow here and a download step there, and the app's build starts to depend on the network.

### An upload from the pipeline straight to the site's S3 bucket

* Good, because data fixes reach users without a deploy of the app.
* Bad, because the app's deploy runs `aws s3 sync --delete`, which would delete any file it does not know outside `assets/`.
* Bad, because the deploy role trusts only the app's repository, so it needs new AWS permissions.
* Bad, because a dataset with a new column could go live before the code that reads it.

## More Information

Revisit when the dataset changes often enough for the copy to become a nuisance, or when a second app needs it. File sizes are in [the research on food composition sources](../research/2026-12-24-food-composition-sources.md).
