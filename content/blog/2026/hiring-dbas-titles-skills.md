---
title: "DBA, Database Engineer, or Data Engineer?"
description: "What two samples of job postings say about database titles."
author: "Chris Grobauskas"
date: "2026-12-08T00:04:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Mainframe
  - Leadership
  - Hiring
  - Research
draft: false
---

Some of the interviews I've sat in on were for DBA roles. The candidates were often good. They just weren't DBAs.

That was because we posted the job as a Data Engineer position.

<!-- more -->

## What I Mean by DBA

Before titles, what is the job? This post is about operational databases, the systems of record that run the business day to day. Analytical databases can have DBAs too, but they're not my focus here.

My archetype for a DBA has always been a "full-stack" DBA. By full-stack I mean someone who works with software engineers across database design, development, and administration for a business domain's data. Sometimes this is called an [Application DBA, as opposed to a System DBA](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm#tab-2), who installs and supports database software at the system or platform level.

I prefer DBAs to own logical and physical data design through implementation. You get better design from the person who knows the database the data will live in and who works through the design changes. Sometimes design and implementation are separate roles, but in my experience, when they are, the DBA ends up redoing some of the design work.

The lines vary by organization and platform. If your data work is split across several roles, ask whether combining some of them would reduce handoffs and build expertise. Subdivide the work too far and nobody has the skills to do the whole job.

## Titles May Not Describe the Work

If you've been in the workforce for more than a couple of years, you know titles aren't consistent across companies. One company's Senior Engineer can be another company's Staff Engineer, while a third uses Senior Engineer for the level below that. It's _very_ confusing.

Titles and responsibilities also shift over time. In my career, software development titles have gone from Systems Analyst and Programmer to Developer to Engineer.

In my experience, data roles may be even more confusing, because many organizations are still adopting Engineer titles. Outside data management, there's also a lot of confusion about the difference between supporting operational and analytical systems. Add to that some companies splitting the work of a single Database Administrator role into several specialized roles ... well, it's a lot.

So what should we do instead of obsessing over titles for DBA roles?

1. Match base job titles to the work, based on the skills required and the market.
2. Build a career progression with increasing autonomy and responsibility.
3. Add qualifiers such as Lead or Senior where they fit that progression and signify higher responsibility levels, so people have room to grow.

For a job posting, that means being clear about the skills required, the role's level, and the scope of responsibility. For senior roles, say how much autonomy the role has and how large its span of control is. The title still matters, though. It's the first filter a candidate applies when searching.

I think pay bands should follow market rates for the work, but in your organization the title may also affect the pay range. Some organizations tie higher pay to an "Engineer" title.

## Data Engineers Everywhere All at Once

At my company, analytical data roles were the first data roles to get Engineer in their titles. When this happened, I felt operational data roles supporting systems of record needed it too. A "keep up with the Joneses" job title change. I thought it would be hard to hire good candidates without Engineer in the title.

> I've held the Data Engineer title myself, but I've changed my mind. I'd rather use the older DBA title for database design and administration work.

My first preference is **Database Administrator**. My second is **Database Engineer** if you need the title to line up with engineering pay bands. If you use it, say in the ad that the work is database administration, because Database Engineer can also mean someone who builds database engines such as PostgreSQL or Db2.

A related title is **Database Reliability Engineer**, which leans toward site reliability and platform work. I support the title, but in my experience, it isn't a completely new role. Database System Administrators (DBSAs) were doing much of that work for at least two decades before the 2017 [Database Reliability Engineering](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) book popularized the name.

What you should _not_ call a DBA is **Data Engineer**, because that title more commonly means someone who specializes in pipelines, data cleansing, and other work for analytical systems. Keep in mind you may have Database Administrators in the analytical space too. That's another reason calling everyone a Data Engineer is confusing.

## Job Posting Sample

I wanted to see if job postings matched my preference. If they didn't, I'd have to change my mind.

I used GitHub Copilot and Claude Code to help collect and compare descriptions from two sources: a LinkedIn dataset and the Himalayas remote jobs API. I kept four titles separate in the analysis: **Database Administrator**, **Database Engineer**, **Database Reliability Engineer**, and **Data Engineer**.

As a simple comparison, I asked **what percentage of ads with each title mentioned a word or topic?** An ad that mentioned backups five times counted once.

In the LinkedIn sample, **60% of DBA ads mentioned backup or recovery, compared with 2% of Data Engineer ads**. Pipelines went the other way: **2% of DBA ads and 65% of Data Engineer ads** mentioned them. The Himalayas sample showed the same general contrast.

[![Twelve work themes by title. Backup or recovery appears in 60% of LinkedIn Database Administrator ads, 38% of Database Engineer ads, and 2% of Data Engineer ads. On Himalayas the shares are 85%, 65%, and 7%, and all 10 Database Reliability Engineer ads mentioned it. LinkedIn had no Database Reliability Engineer ads. Pipelines show the opposite pattern.](/images/dba-roles/dba-vs-data-engineer-term-share.svg)](/images/dba-roles/dba-vs-data-engineer-term-share.svg)

_Figure 1. Each line's length is the share of ads with that title that mentioned the topic. For titles with fewer than 30 ads, the count is shown too, such as 6/16. [See the counts](/images/dba-roles/posting-theme-counts.html) or [how I collected and counted the ads](/blog/2026/hiring-dbas-methods/#how-i-pulled-the-job-ads)._

These are only two samples. A market survey might find different results. Three caveats: (1) some title groups are small, (2) the ads mostly describe non-Mainframe roles, and (3) keywords don't always count what you expect; for example, "analytical" could mean analytics work or an analytical mindset. In an [AI-labeled spot check](/blog/2026/hiring-dbas-methods/#checking-the-keyword-matches), only 8 of 20 sampled analytics matches in DBA ads were real reporting or business intelligence work.

Of course, Data Engineer and DBA roles can also overlap. Most data management roles need an understanding of data modeling and design, even when they use it for different kinds of systems.

The results do back up my experience. Database Administrator is a better title when maintaining an operational database is the main job. It is also the more common title for that work. Data Engineer fits better when the main job is building and maintaining data pipelines or other analytical processing.

**About the tools:** The scripts behind this review and its chart were written with GitHub Copilot and Claude Code. I defined the requirements and reviewed the code and its output.

## Describe the Work in Shared Language

Keep in mind, though, that a title doesn't tell you what a specific role at a specific employer will include. A DBA at a small shop will likely have a broader job than one at a large employer with room for some specialization.

To help candidates understand the role at your company, use consistent language. Ideally, employers would share that language for common skills.

Skills frameworks give you that shared language. My HR (Human Resources) friends will know these three: [O\*NET](https://www.onetonline.org/), [SFIA](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles), and [ESCO](https://esco.ec.europa.eu/en). This [post by Amanda Coolidge on pressbooks.com](https://pressbooks.com/skills-based-learning/skills-frameworks-101/) gives more detail on these frameworks and on a proprietary one I didn't look at.

[SFIA use is licensed](https://sfia-online.org/en/about-sfia/licensing-sfia). Personal career development and most internal staff-development use are free, but using SFIA across a large organization, or commercially, needs a paid license.

I used the same tools to fetch data-related titles from all three frameworks. Then I grouped them by work area, combined spelling variants, and removed seniority qualifiers. I also added three titles I use in this series; they are marked with an asterisk (\*).

- The table below groups the titles by work area. The [grouped title list](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/blob/main/code/dba-job-titles/data/frameworks/grouped_operational_titles.csv) shows which framework titles went into each row.
- The [methods page](/blog/2026/hiring-dbas-methods/#role-titles) explains how it was built.

If you're posting IT roles, it's worth reading the frameworks' own descriptions of the work in each role.

| Work area                                  | Role titles                                                                                                                                                                                                                                                                       |
| :----------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Architecture and design                    | Data Administrator; Data Architect; Data Modeler; Database Architect; Database Design Analyst; Database Design Engineer; Database Design Specialist; Database Designer; Database Modeler                                                                                               |
| Database development and engineering       | Database Developer; Database Engineer                                                                                                                                                                                                                                             |
| Database administration and platform       | Database Administrator; Database Maintenance Engineer; Database Management System Specialist; Database Support Engineer; Database System Administrator\*; Database System Programmer\*                                                                            |
| Performance, reliability and recovery      | Data Recovery Planner; Database Backup and Recovery Specialist; Database Monitoring Specialist; Database Optimization Engineer; Database Performance Analyst; Database Reliability Engineer\*; Database Troubleshooting Specialist                                                  |
| Security and access                        | Database Access Manager; Database Security Administrator                                                                                                                                                                                                                          |
| Data engineering, integration and movement | Data Engineer; Data Integration Architect; Data Integration Engineer; Data Integration Specialist; Data Integrator; Data Migration Engineer; Data Orchestration Engineer; Data Pipeline Engineer; Database Integrator; Database Migration Engineer; Database Replication Engineer |
| Data platform and operations               | Data Infrastructure Engineer; Data Operations Engineer; Data Platform Engineer; Data Production Engineer                                                                                                                                                                          |

\* My addition, not a framework title.

Several titles can describe similar work. Roles overlap. Different organizations draw the boundaries differently. Each framework also has gaps and is fairly generic.

So pick the title that matches the work. Let the job description do the rest. The title gets the right people to read the ad. The description tells them whether it's their job.

Next: [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/).

## Links

- [Do We Still Need DBAs? A Series on Database Roles](/blog/2026/dba-roles-series/) - the introduction to the series
- [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/) - part 2, hiring, transferable skills, and career paths
- [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/) - part 3, domain DBA teams and shared platform teams
- [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/) - part 4, which tasks belong to DBAs, product teams, and the platform
- [DBA Role Series: Sources and Methods](/blog/2026/hiring-dbas-methods/) - data, charts, and scripts behind the series
- [Scripts and data](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/dba-job-titles) - title rules, saved counts, checks, and rebuild instructions
- [Database Administrators and Architects - BLS Occupational Outlook Handbook](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm#tab-2) - what DBAs do, including application and system DBAs
- [O\*NET OnLine](https://www.onetonline.org/) - US occupational skills and tasks
- [O\*NET database](https://www.onetcenter.org/database.html) - the downloadable release used here
- [SFIA standard industry skills profiles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles) - SFIA's role families and job titles
- [SFIA licensing](https://sfia-online.org/en/about-sfia/licensing-sfia) - when SFIA use needs a license
- [SFIA 9 skills for role families and job titles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) - the role-group page the collection script reads
- [SFIA skills JSON](https://sfia-online.org/en/tools-and-resources/prompt-gallery/data/skills.json/@@download/file) and [SFIA levels JSON](https://sfia-online.org/en/tools-and-resources/prompt-gallery/data/levels.json/@@download/file) - SFIA's downloadable skill and level data
- [ESCO](https://esco.ec.europa.eu/en) - the European skills, competences, and occupations classification
- [ESCO API](https://ec.europa.eu/esco/api) - the API used to collect ESCO occupations
- [Skills Frameworks 101 - Amanda Coolidge](https://pressbooks.com/skills-based-learning/skills-frameworks-101/) - an overview of skills frameworks
- [LinkedIn Job Postings (2023-2024) - Kaggle](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/versions/13) - the historical job-posting sample in Figure 1 ([publisher's metadata](https://api.kaggle.com/v1/datasets/view/arshkon/linkedin-job-postings), [version 13 ZIP](https://api.kaggle.com/v1/datasets/download/arshkon/linkedin-job-postings?datasetVersionNumber=13))
- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) - the license for the Kaggle dataset
- [Himalayas job search API](https://himalayas.app/jobs/api/search?q=database%20administrator&page=1) - the remote job-posting sample behind Figure 1
- [Database Reliability Engineering - Laine Campbell and Charity Majors](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) - SRE practices applied to databases

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
