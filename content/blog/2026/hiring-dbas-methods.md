---
title: "DBA Role Series: Sources and Methods"
description: "Where I got the job ads, what the percentages mean, and how I used skills frameworks in the DBA role series."
author: "Chris Grobauskas"
date: "2026-12-08T00:03:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Hiring
  - Research
draft: false
build:
  list: never
---

Want to check my numbers? This page explains where they came from and how to rebuild them.

This is a companion post to [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/), part 1 of the [DBA role series](/blog/2026/dba-roles-series/). It also covers the figures in parts 2 to 4.

<!-- more -->

I wanted to know if job ads matched my experience of database roles. So I counted how often ads for each title mentioned a few kinds of work.

**About the tools:** The scripts and diagrams were generated with GitHub Copilot and Claude Code from my requirements. I reviewed the code and its output.

## What Each Figure Is Based On

Only part 1 has measured results. Part 2's Figure 2 restates SFIA's published level ranges. The other figures are my examples and recommendations.

| Post | Figure | What it is | Based on |
|---|---|---|---|
| Part 1 | Figure 1, the posting chart, and its [count tables](/images/dba-roles/posting-theme-counts.html) | Measured | Two samples of job ads ([below](#how-i-pulled-the-job-ads)) |
| Part 1 | The role-title table | Framework titles, my grouping | O\*NET, ESCO, and SFIA titles ([below](#role-titles)) |
| Part 2 | Figure 1, recovery on three platforms | Illustration | My description, checked against the Db2, PostgreSQL, and Aurora documentation linked in the post |
| Part 2 | Figure 2, SFIA 9 skill levels | Reference | Level ranges typed in from each skill's SFIA 9 page; the grouping is mine |
| Part 3 | Figure 1, domain teams and a shared platform | Illustration | My description of the domain DBA model |
| Part 4 | Figure 1, the role matrix | Opinion | My recommendation, typed into a script that draws it |

The illustrations have no data behind them. I described what each should show. AI tools drew them.

## How I Pulled the Job Ads

I used two sources I could read in bulk:

- **LinkedIn via Kaggle:** a third-party [LinkedIn job postings dataset](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13) (version 13). The ads I kept were listed in April 2024. Because it's a fixed download, anyone with the same file gets the same ads.
- **Himalayas:** the public [remote jobs search API](https://himalayas.app/jobs/api/search?q=database%20administrator&page=1), searched on December 2, 2026 for "database administrator," "DBA," "database engineer," "data engineer," "database reliability engineer," and "DBRE." The API shows current listings, so a new search will give different ads.

From each source, I kept ads whose title matched exactly one of four job titles, allowing extras like "Senior." I dropped leadership titles (manager, director, VP, and so on) and descriptions under 80 words. For English, I used a rough check: an ad needed enough common English words like "the" and "and." For duplicates, I dropped any ad that matched one I'd already kept on title and employer, or on its first 60 words.

Some title groups are very small. In the full LinkedIn dataset of 123,849 ads, Data Engineer and Database Administrator titles were far more common than Database Engineer. There were no Database Reliability Engineer titles at all. The Himalayas counts mostly reflect how many search pages I read for each title, so don't compare them across titles.

| Source | Database Administrator | Database Engineer | Database Reliability Engineer | Data Engineer |
|---|---:|---:|---:|---:|
| LinkedIn via Kaggle | 154 | 16 | 0 | 277 |
| Himalayas | 103 | 26 | 10 | 287 |

## How I Counted

For each topic, I picked a few words. For backup and recovery, I looked for words like "backup," "restore," and "recovery." Then I counted the ads that used any of them anywhere in the ad.

**The percentage is just the share of ads that mentioned the topic.** 93 of the 154 LinkedIn DBA ads mentioned backup or recovery, so that's 60%. It doesn't mean 60% of the job is taking backups.

An ad counts once per topic, no matter how many times it repeats the word. One ad can count toward several topics, so the percentages don't add up to 100%.

Some groups are small, so for any group under 30 ads, the chart also shows the count. 6 of 16 is a much shakier number than 93 of 154.

The [count tables](/images/dba-roles/posting-theme-counts.html) show every number.

## Checking the Keyword Matches

To see whether the keywords caught real work, I drew a random sample of up to 20 matching LinkedIn ads per topic for the DBA and Data Engineer titles, and pulled about 25 words around each match. **Claude Code labeled those snippets as relevant or not using a written rubric; I haven't reviewed the labels one by one.**

For most topics, nearly every sampled match was real work. Analytics was the exception for DBA ads: Claude Code labeled only 8 of 20 matches as real reporting or business intelligence work. The rest were mostly phrases like "strong analytical skills." The check only looked at ads that matched, so it tells you about false positives, not about ads the keywords missed.

The Mainframe count in the caveats below comes from the same script, but it's a plain keyword count ("mainframe," "z/OS"), not a labeled check.

## Caveats

This is a quick look at two samples of job ads, not a survey of the job market.

- Most of the ads are for non-Mainframe roles (only 7 of the 154 LinkedIn DBA ads mentioned the Mainframe or z/OS).
- A keyword match can be a false positive: "analytical skills" counts as analytics. Likewise, "back-up" could mean covering for someone on call, not database backups.

Your HR team may have hiring data that better represents your market.

## Role Titles

The role-title table in part 1 started with every O\*NET, ESCO, and SFIA title, including alternate and example titles, with a word starting with "data" (which also catches "database"). I collected them on November 22, 2026, from O\*NET release 31.0, the ESCO API, and SFIA 9.

From that list, I picked the titles for operational database work and sorted them into seven work areas. Those choices are mine, not the frameworks'. I also added three titles I use in the series that no framework lists: Database System Administrator, Database System Programmer, and Database Reliability Engineer. They're marked with an asterisk in the table. The [grouped title list](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/blob/main/code/dba-job-titles/data/frameworks/grouped_operational_titles.csv) shows which framework titles went into each row.

## Reproducing This

The [scripts and data](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/dba-job-titles) have the exact title rules, filters, keyword lists, and commands. I publish the counts, not the ad text.

- **Without downloading anything,** you can redraw the posting chart, the count tables, the title table, the SFIA level chart, and the role matrix. You can also check the chart against the saved counts. You need Python 3, with no extra packages.
- **To rebuild the LinkedIn counts,** download the same Kaggle file. The script checks that it's the same version.
- **To refresh the framework titles,** rerun the fetcher. It needs network access and takes about 7 minutes. Newer framework releases may add or drop titles.
- **The Himalayas sample can't be rebuilt** because the API only shows current listings. You can collect a new sample with the same rules.

## Links

- [Do We Still Need DBAs? A Series on Database Roles](/blog/2026/dba-roles-series/) - the introduction to the series
- [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/) - part 1, the work behind the titles
- [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/) - part 2, hiring, transferable skills, and career paths
- [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/) - part 3, domain DBA teams and shared platform teams
- [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/) - part 4, which tasks belong to DBAs, product teams, and the platform
- [Scripts and data](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/dba-job-titles) - title rules, saved counts, checks, and rebuild instructions
- [LinkedIn Job Postings (2023-2024), version 13 - Kaggle](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13) - by Arsh Koneru and contributors, including `zoeyyuzou`; the figures adapt this dataset under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Himalayas job search API](https://himalayas.app/jobs/api/search?q=database%20administrator&page=1) - the remote posting sample
- [O\*NET database](https://www.onetcenter.org/database.html) - National Center for O\*NET Development, occupation titles adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [ESCO API](https://ec.europa.eu/esco/api) - European Commission occupations
- [SFIA 9 skills for role families and job titles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) and [SFIA licensing](https://sfia-online.org/en/about-sfia/licensing-sfia) - SFIA Foundation role groups and reuse terms

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
