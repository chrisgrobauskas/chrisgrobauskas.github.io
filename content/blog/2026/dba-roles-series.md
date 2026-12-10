---
title: "Do We Still Need DBAs? A Series on Database Roles"
description: "Database Roles: a four-part series on what DBAs do, how to hire them, and how to organize them in a hybrid Mainframe and Cloud shop."
author: "Chris Grobauskas"
date: "2026-12-08T00:05:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Mainframe
  - Leadership
  - Hiring
  - Teams
draft: false
---

The U.S. Bureau of Labor Statistics [projects 0% growth](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm#tab-6) for database administrators from 2025 to 2035, since many companies now operate in the Cloud. For database architects, it projects 9%.

So do you still need Database Administrators (DBAs)? I think you do, but what does the job look like when you run both Mainframe _and_ Cloud systems?

<!-- more -->

> Cloud providers automate some installation and system management, but someone still has to design databases, review changes, and make sure recovery works. That's the DBA role this series is about.

Your organization may not have anyone titled Database Administrator, but you probably have people doing DBA work. That's especially true in organizations with several business domains and large enterprise systems.

My background is in financial services, working with Db2 and PostgreSQL across multiple platforms, including the Mainframe. I'll use [Db2 on the Mainframe](https://www.ibm.com/products/db2-for-zos) and [Amazon Aurora PostgreSQL](https://aws.amazon.com/rds/aurora/) as examples, but the series applies to other databases too. It's about operational databases, the systems of record that run the business day to day, not analytical ones.

If your experience is different, I'd like to hear about it. Feel free to email me or message me on [LinkedIn](https://www.linkedin.com/in/chris-grobauskas/).

## The Series

1. **What should we call the role?** In [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/), I look at which title makes hiring easier.
2. **Who can do it, and what can they support?** In [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/), I look at transferable skills, what to ask in an interview, and what a career progression might look like for a DBA.
3. **Where does the work belong?** In [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/), I look at when a product team can own its database, when domain DBA teams help, and how an enterprise DBA team supports them.
4. **Which tasks are the DBA's?** In [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/), I draw the lines around architecture and design, database logic, access, production support, recovery, and platform work, then answer the series question.

## Links

- [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/) - part 1, the work behind the titles
- [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/) - part 2, hiring, transferable skills, and career paths
- [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/) - part 3, domain DBA teams and shared platform teams
- [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/) - part 4, which tasks belong to DBAs, product teams, and the platform
- [DBA Role Series: Sources and Methods](/blog/2026/hiring-dbas-methods/) - data, charts, and scripts behind the series
- [Database Administrators and Architects - BLS Occupational Outlook Handbook](https://www.bls.gov/ooh/computer-and-information-technology/database-administrators.htm) - U.S. job outlook for 2025 to 2035
- [Database Change Management - DORA](https://dora.dev/capabilities/database-change-management/) - research-backed practices for delivering database changes
- [Amazon Aurora - AWS](https://aws.amazon.com/rds/aurora/) - managed MySQL- and PostgreSQL-compatible database
- [Db2 for z/OS - IBM](https://www.ibm.com/products/db2-for-zos) - Db2 on the Mainframe
- [Database Reliability Engineering - Laine Campbell and Charity Majors](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) - SRE practices applied to databases

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
