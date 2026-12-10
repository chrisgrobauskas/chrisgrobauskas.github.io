---
title: "Hiring and Growing DBAs Across Platforms"
description: "Which database skills do you need on day one, which can you teach, and where does the job lead?"
author: "Chris Grobauskas"
date: "2026-12-08T00:02:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Mainframe
  - Leadership
  - Hiring
draft: false
---

If I needed someone to support Aurora PostgreSQL, would I interview a Mainframe Db2 DBA?

I would, knowing they'd have new skills to learn before going on call for a new database. With training, Mainframe DBA skills largely transfer to non-Mainframe systems. I think the reverse is also true, though moving in that direction is harder (but not impossible).

> The core experience of database administration for large relational databases is transferable.

<!-- more -->

In [part 1](/blog/2026/hiring-dbas-titles-skills/), I looked at what employers call the job. The title gets a candidate's attention, but people apply based on the skills, seniority, pay, and whether the job is a dead end.

## Skills Across Platforms

If your team supports several database systems (especially with the Mainframe in the mix), name them all in the job description. Then say which one the new hire will support first and which they can learn on the job.

A DBA who understands SQL tuning, good data design, and point-in-time recovery doesn't have to learn the ideas again. If your platforms are new to them, they do have to learn how to run and verify a restore there. That's true even between "flavors" of PostgreSQL.

DBA positions are harder to fill because the work is a specialty. Don't let the perfect be the enemy of the good. For internal postings, knowledge of the data domain may be harder to gain than procedures or command syntax that someone can look up.

### Two Types of PostgreSQL

An on-premises PostgreSQL DBA will find most skills transfer to Amazon Aurora PostgreSQL. Aurora is [PostgreSQL-compatible](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.AuroraPostgreSQL.html), but it isn't stock PostgreSQL. AWS rebuilt the storage layer underneath it. SQL and DDL (Data Definition Language, the statements that create tables and indexes) are very close, but platform operations and some engine behavior differ.

The DBA would need to learn different restore procedures, where settings live (parameter groups rather than configuration files), and which extensions and settings Aurora supports. Other Cloud providers have similar differences. In general, Cloud providers automate _part_ of the platform work: allocating storage, installing and patching the database software, and providing tools for backups, recovery, and access control.

What they don't manage is your data. They don't decide who should have access, check that your restores actually work, or make sure the people are trained. That's still your job.

> One of my coworkers likes to say "a fool with a tool is still a fool," a line often attributed to [Grady Booch](https://en.wikipedia.org/wiki/Grady_Booch). The tool doesn't make anyone good at the job. Training and experience do.

### PostgreSQL and z/OS Db2

Mainframe DBAs will find that table and index design transfers to PostgreSQL or Aurora. These skills are broadly similar across relational databases, though syntax and tuning vary.

What's different is the tooling. On z/OS, backup and recovery, object reorganization, statistics collection, and bulk loads use their own utilities, such as IBM LOAD, IBM REORG, or vendor products. Mainframe DBAs also work with JCL (Job Control Language, which runs batch jobs), REXX (a scripting language), ISPF panels (the z/OS menu interface), job schedulers like BMC Control-M, and vendor performance tools. They also need to understand the Mainframe environment itself. The concepts carry over, but many of the commands and interfaces are different.

Db2 teams version and automate their changes too, with either older tools like JCL and REXX or newer ones. IBM and other vendors now sell Git-based and DevOps tooling for Db2 for z/OS, but whether those tools are fully featured (and whether many shops have adopted them) is a different question.

> _I think both camps can learn the other's tools._ Switching platforms is hard, but possible.

I'm one example. I started on HP 3000/MPE (the platform in [The Neglect Trap](/blog/2026/neglected-systems/)), then moved through HP-UX and Linux to the Mainframe and on to AWS. When I learned Db2 for z/OS, I was also learning JCL, the utilities, and ISPF. I also supported PostgreSQL on premises, where a dedicated platform team handled the installation. On AWS, I learned Terraform to provision Aurora PostgreSQL and Flyway with GitLab CI to deploy schema changes, and picked up Python and Bash along the way. It was a different toolchain, but creating tables and indexes was not wildly different.

[![Design skills like keys, joins, most data types, and indexes carry over between platforms. Recovery steps and infrastructure work change: Db2 recovers from image copies and logs, and a platform team installs Db2. PostgreSQL restores a base backup and replays the logs, and a platform team runs the server. Aurora restores into a new cluster, and AWS runs the infrastructure.](/images/dba-roles/database-skill-layers.svg)](/images/dba-roles/database-skill-layers.svg)

_Figure 1. Design skills carry over; recovery steps and infrastructure work change by platform. In an interview, ask candidates how they'd recover a database and prove the data is good, then which steps would change on your platform._

I'm oversimplifying administration work here. Each platform has things the other's DBAs won't know. For example, Db2's `REORG` utility can remove rows while it reorganizes a table, which is far more efficient than running millions of `DELETE` statements. PostgreSQL has no utility like it. A Db2 DBA probably won't know how PostgreSQL's `VACUUM` cleans up after deletes.

<details>
<summary>How Db2 REORG DISCARD compares with PostgreSQL</summary>

Db2's `REORG` utility can `DISCARD` rows based on criteria while it reorganizes a table space. It works outside SQL, so it does not have to log those rows as deletes or fire triggers. An online `REORG` doesn't log the reload either, so it takes an inline image copy to keep the data recoverable. If the table has referential constraints, related tables go into CHECK-pending and need a `CHECK DATA` run afterward. It's an optimized tool for some data retention jobs. On PostgreSQL, you either `DELETE` the rows and let `VACUUM` clean up the old row versions, or design partitions you can drop (also a possibility on Db2).

</details>

The point is that these differences are learnable. If you support more than one database platform, do you need a Mainframe DBA _and_ a PostgreSQL DBA? Or can each learn the other's platform over time, even if they start with one? I lean toward the second, with platform specialists handling installation and provisioning (see [part 4](/blog/2026/dba-work-boundaries/#platform-support-and-tools)).

## Hiring for the Work

What does that mean for job descriptions?

### Write the Job Description

By job description, I mean your internal description of the job, not the posting. Ideally, you have descriptions for all of your roles and can customize a generic one for a specific opening. Either way, write it before anyone drafts an ad, and answer these questions:

1. **Which platforms, and which one first?** List every database the team supports that a candidate would work with, including versions, and note whether each is self-managed or a Cloud service. Define how critical each one is. Then note the platform the new hire will support first.
2. **What's needed on day one, and what can you teach?** Require deep experience only for work they can't learn on the job. The more senior the role, the more you should expect. Even so, I'd treat most platform-specific tools as trainable, as long as the candidate knows at least one in your set. List the tools the person will need to know or learn.
3. **Where does the job start and stop?** Spell out who owns data design, schema changes, database access and grants, infrastructure, and application incidents: the DBA, the product team, or a platform team. Parts [3](/blog/2026/dba-teams-business-domains/) and [4](/blog/2026/dba-work-boundaries/) go into those boundaries.
4. **What does success look like?** For example, restores that meet your recovery point objective (RPO, how much data you can afford to lose) and recovery time objective (RTO, how long you can afford to be down), upgrades without outages, or faster queries for a key workload.
5. **What's the operating burden?** On-call frequency, escalation, maintenance windows, and compliance work. Include which production access the DBA needs every day and which is for emergencies only. Does the job require a security clearance for government work?
6. **What title, level, and pay fit the work?** This is where HR should help: Database Administrator, or Database Engineer if that's your organization's term, but not Data Engineer ([part 1](/blog/2026/hiring-dbas-titles-skills/) explains why).
7. **Where does the job lead?** Know the next step before a candidate asks. More on that in [Career Paths](#career-paths) below.

Don't look only for experienced DBAs, either. Developers with an interest in data can grow into the job. The people already supporting your systems are a good place to start (see [Legacy Teams](/blog/2025/legacy-teams/)). If someone knows your data and some of your tools, hire for the skills that transfer.

### Write the Ad

The ad is for the candidate and should be a subset of what you collected above. Be clear which databases they'll support on day one and which ones you'll teach them.

Many jurisdictions are starting to require pay ranges in job postings, so talk with HR about the rules where you hire.

> Even where it isn't required, posting the range saves everyone time by making sure you're in the same ballpark.

Here's a fictional billing team DBA ad:

#### Sample Ad: Senior Database Administrator, Billing

You'll join the billing domain's DBA team and work with the engineers who build our invoicing system. The team supports Aurora PostgreSQL and Db2 on z/OS. If you know one, we'll train you on the other.

**What you'll do:** Run restore drills and work with billing to confirm the recovered invoices are correct. Design and review schema changes with developers before they're released. Find slow billing queries and make sure the fix holds up under production load. This role combines data design and database administration.

**What you need on day one:** Experience supporting production relational databases, including relational data modeling, DDL, and schema deployment, plus performance tuning. Experience performing backup and recovery is required.

**What we'll teach you:** Recovery and monitoring on whichever platform is new to you, Aurora or Db2, and our deployment pipeline. You'll shadow an experienced DBA before joining the on-call rotation.

**Growth opportunities:** This role is part of an individual contributor career path within our technology department. Senior positions, such as Data Architect, are available for career growth. College tuition assistance is also available.

**Working arrangements:** Remote within the US. After training, one week on call in eight, plus one week as the escalation backup, so you're on call no more than a quarter of the time. Annual base salary: $115,000 to $140,000, plus health insurance and paid leave.

---

The salary and rotation are made up. Your posting may need more detail. A rotation of eight with a backup matches the minimum Google suggests for its site reliability engineering teams ([part 3](/blog/2026/dba-teams-business-domains/#business-domains) has the numbers). I left out a years-of-experience requirement. You'll still want to know the candidate's experience level, so ask about it in the interview.

### Run the Interview

I recommend structured interviews.

The U.S. Office of Personnel Management, which sets hiring practice for the federal government, publishes a [guide to structured interviews](https://www.opm.gov/policy-data-oversight/assessment-and-selection/structured-interviews/guide.pdf). Basically, ask every candidate the same questions in the same order, and score the answers on a rating scale you agree on in advance.

To test whether the candidate can do the job, I would:

1. **Put DBAs on the panel.** They know what the work looks like in production and can tell real experience from good vocabulary. A resume full of the right tool names isn't proof of either.
2. **Ask about the work in the ad.** Ask how they'd restore a database and prove the application can use it. For tuning work, give them a sample query and ask what they'd check before changing an index. Try to include questions for all key job duties. Ask about their experience level too: how long they've done the work, the size and importance of the systems they supported, and how much autonomy they had.
3. **Score the reasoning, but keep track of the platform.** Give points for experience in each category, but note which database it was on. People can learn other databases, so treat matching platform experience as a tiebreaker between otherwise equal candidates. Say so in your rating scale. Otherwise it undercuts the ad's promise to train.

## Career Paths

Hiring is the start. Good candidates will ask during the interview where the role goes next. Teams large enough to include multiple experience levels give people room to take on more responsibility. A posted growth path also tells candidates the role isn't a dead end.

### Entry-Level

I see development experience as a nice-to-have in a candidate, but I would not rule out someone without it for _entry-level_ roles.

We need to fill entry-level roles if we want senior applicants in the future. Teams also need enough capacity to onboard and train new DBAs until they are ready for more autonomy.

### Using SFIA Levels

I like the [SFIA framework](https://sfia-online.org/en/sfia-9/responsibilities) (Skills Framework for the Information Age) because it has seven levels of responsibility, from Level 1 (Follow) to Level 7 (Set strategy, inspire, mobilize). Autonomy is one of the attributes that separate the levels, along with influence, complexity, knowledge, and business skills and behaviors. A more senior DBA works more independently, but also influences more people, handles more complex work, and is accountable for larger outcomes. Check SFIA's [licensing terms](https://sfia-online.org/en/about-sfia/licensing-sfia) before you use it; [part 1](/blog/2026/hiring-dbas-titles-skills/#describe-the-work-in-shared-language) covers when you need a paid license.

In SFIA 9 terms, the DBA role in this series combines four data skills: [data modeling and design](https://sfia-online.org/en/sfia-9/skills/data-modelling-and-design), [database design](https://sfia-online.org/en/sfia-9/skills/database-design), [database administration](https://sfia-online.org/en/sfia-9/skills/database-administration), and [data management](https://sfia-online.org/en/sfia-9/skills/data-management). All four start at Level 2, where someone assists others under routine supervision.

A DBA also uses some general IT skills that SFIA doesn't tie to databases: [identity and access management](https://sfia-online.org/en/sfia-9/skills/identity-and-access-management) for grants; [programming](https://sfia-online.org/en/sfia-9/skills/programming-software-development) for database logic, support scripts, and data conversions; [change control](https://sfia-online.org/en/sfia-9/skills/change-control) and [deployment](https://sfia-online.org/en/sfia-9/skills/deployment) for schema changes; and [incident](https://sfia-online.org/en/sfia-9/skills/incident-management) and [problem management](https://sfia-online.org/en/sfia-9/skills/problem-management) for production support.

That mix matches the best DBAs I've worked with. The most senior had also spent more than a decade as software engineers first.

[![SFIA 9 level ranges for the skills a DBA uses. Core data skills: data modeling and design, database design, and database administration run from Level 2 to 5, and data management runs from Level 2 to 6, with Level 6 marked as a step beyond. Supporting skills: identity and access management and incident management run from Level 1 to 6; programming/software development, change control, and deployment from 2 to 6; problem management from 2 to 5. Steps beyond Level 5: solution architecture from 4 to 6, and enterprise and business architecture from 5 to 7. A dashed line after Level 5 marks where the design and administration skills stop.](/images/dba-roles/sfia-dba-skill-levels.svg)](/images/dba-roles/sfia-dba-skill-levels.svg)

_Figure 2. Where each skill's SFIA 9 levels start and stop. The design and administration skills stop at Level 5; data management's Level 6 and the architecture skills are the steps beyond. [How I built this chart](/blog/2026/hiring-dbas-methods/#what-each-figure-is-based-on)._

SFIA's [illustrative profiles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) split this work. Its Database Administrator profile sits in data operations, next to deployment and change control. Its data engineering profile has the design skills and data management, but not database administration. I'm arguing for one role that's broad _and_ deep.

> SFIA describes skills, not job titles, so one DBA role can combine all of these skills and still follow its guidance.

A broad and deep role is also what allows career growth. As someone grows, they should take on more responsibilities while deepening existing ones.

### Senior Roles

Growing from junior to senior DBA means more autonomy and, often, deep expertise in the platforms and data domains you support. Is that enough?

Not by SFIA's measure. As Figure 2 shows, the design and administration skills stop at Level 5. For more senior DBAs, look at data management, which reaches Level 6. That fits a move from a domain DBA team to the enterprise DBA team, which owns governance, standards, and other enterprise data management work ([part 3](/blog/2026/dba-teams-business-domains/#an-enterprise-team-and-a-guild)). For a move toward data architecture, see SFIA's illustrative [Data Architect profile](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles), which adds [solution architecture](https://sfia-online.org/en/sfia-9/skills/solution-architecture) (up to Level 6) and [enterprise and business architecture](https://sfia-online.org/en/sfia-9/skills/enterprise-and-business-architecture) (up to Level 7).

### Why You Need Senior Data Roles

Many organizations already have a career progression for software engineers that includes senior individual contributor positions like [Staff+](https://staffeng.com/). Data needs the same.

> If the DBA role is a dead end, your best DBAs will leave for roles that aren't.

Senior data roles should require experience beyond DBA duties. That can come from stewarding a cross-team DBA community of practice, which builds influence without leaving database work behind. It can also come from development or architecture experience earlier in a career, which makes someone a strong Data Architect candidate.

Moving past the most senior DBA role may mean gaining experience in application development, architecture, reliability, or platform work through a lateral move or rotation. If so, be upfront about that.

### Publish the Path

Publish your career paths for specialized roles so people can plan their careers. If the only visible growth is somewhere else, people will reasonably go there. I would have. If there hadn't been room to grow past my DBA role, I'd have looked for work somewhere else. I wrote about that pull in [The Neglect Trap](/blog/2026/neglected-systems/).

Experienced DBAs, especially for the Mainframe, are already hard to find. Don't create dead-end roles without _very_ careful consideration.

Next: [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/).

## Links

- [Do We Still Need DBAs? A Series on Database Roles](/blog/2026/dba-roles-series/) - the introduction to the series
- [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/) - part 1, the work behind the titles
- [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/) - part 3, domain DBA teams and shared platform teams
- [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/) - part 4, which tasks belong to DBAs, product teams, and the platform
- [DBA Role Series: Sources and Methods](/blog/2026/hiring-dbas-methods/) - data, charts, and scripts behind the series
- [Legacy Teams](/blog/2025/legacy-teams/) - why the people supporting current systems belong in what comes next
- [The Neglect Trap](/blog/2026/neglected-systems/) - what happens when career growth only exists on the new build
- [Scripts and data](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/dba-job-titles) - the script that draws Figure 2, with the SFIA level ranges it uses
- [Prepare, Investigate, Report](/blog/2023/prepare-investigate-report/) - what DBAs need from developers to help them quickly
- [Structured Interview Guide - U.S. Office of Personnel Management](https://www.opm.gov/policy-data-oversight/assessment-and-selection/structured-interviews/guide.pdf) - consistent questions and scoring
- [SFIA 9 Levels of Responsibility](https://sfia-online.org/en/sfia-9/responsibilities) - the seven levels and generic attributes
- [SFIA licensing](https://sfia-online.org/en/about-sfia/licensing-sfia) - when SFIA use needs a license
- [SFIA 9 Data Modeling and Design](https://sfia-online.org/en/sfia-9/skills/data-modelling-and-design), [Database Design](https://sfia-online.org/en/sfia-9/skills/database-design), and [Database Administration](https://sfia-online.org/en/sfia-9/skills/database-administration) - skill descriptions by level
- [SFIA 9 Data Management](https://sfia-online.org/en/sfia-9/skills/data-management), [Solution Architecture](https://sfia-online.org/en/sfia-9/skills/solution-architecture), and [Enterprise and Business Architecture](https://sfia-online.org/en/sfia-9/skills/enterprise-and-business-architecture) - skills that reach Levels 6 and 7
- [SFIA 9 Identity and Access Management](https://sfia-online.org/en/sfia-9/skills/identity-and-access-management), [Programming/Software Development](https://sfia-online.org/en/sfia-9/skills/programming-software-development), [Change Control](https://sfia-online.org/en/sfia-9/skills/change-control), [Deployment](https://sfia-online.org/en/sfia-9/skills/deployment), [Incident Management](https://sfia-online.org/en/sfia-9/skills/incident-management), and [Problem Management](https://sfia-online.org/en/sfia-9/skills/problem-management) - supporting skills in Figure 2
- [SFIA 9 skills for role families and job titles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) - illustrative profiles, including Database Administrator, data engineering, and Data Architect
- [Staff Engineer: Leadership beyond the management track - Will Larson](https://staffeng.com/) - guides and stories on Staff+ engineering roles
- [Grady Booch - Wikipedia](https://en.wikipedia.org/wiki/Grady_Booch) - the software engineer often credited with "a fool with a tool is still a fool"
- [Working with Amazon Aurora PostgreSQL - AWS](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.AuroraPostgreSQL.html) - Aurora's PostgreSQL compatibility and differences
- [Db2 13 REORG TABLESPACE options - IBM](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=tablespace-syntax-options-reorg-control-statement) - DISCARD, logging, and inline image copies
- [Db2 RECOVER - IBM](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=utilities-recover) - the Db2 recovery example in Figure 1
- [PostgreSQL continuous archiving](https://www.postgresql.org/docs/current/continuous-archiving.html) - the PostgreSQL recovery example in Figure 1
- [Aurora point-in-time restore - AWS](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-pitr.html) - the Aurora recovery example in Figure 1
- [EU Pay Transparency Directive, Article 5](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32023L0970) - pay information for applicants

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
