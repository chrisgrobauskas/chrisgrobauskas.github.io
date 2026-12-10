---
title: "Organizing DBA Teams Around Business Domains and Platforms"
description: "Organize DBAs around business domains and infrastructure around shared platforms. Centralize the platform, federate the data work."
author: "Chris Grobauskas"
date: "2026-12-08T00:01:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Mainframe
  - Leadership
  - Teams
  - Architecture
  - Domain-Driven Design
  - Database Collaboration
draft: false
---

In a large organization, "every product team owns its own database" can turn into chaos, data sprawl, and "nobody owns the database." Assuming you need DBAs, the question is where their boundaries should be and who owns which work.

<!-- more -->

## Who Owns the Work

I'll use DBA as shorthand for people who carry database work from design through implementation and production support ([part 1](/blog/2026/hiring-dbas-titles-skills/) covers the title).

I'm asking who does the data management _work_, not who holds a formal data owner or data steward role. Product teams know their systems and their data, but they aren't data management specialists.

DBAs help them design, protect, tune, maintain, and recover the databases behind your mission-critical systems, which takes both domain knowledge and data management skills. Your DBAs and platform teams also write automation for the work that doesn't need domain knowledge.

Smaller organizations might manage with a few DBAs supporting the entire company, or have software engineers handle data management tasks. Larger organizations with multiple databases supporting several business domains, however, need a deliberate way to coordinate data management.

## Business Domains

What do I mean by business domains?

A business domain is an area of your organization that supports a business function. A shipping domain might track packages and deliveries, while a billing domain manages invoices and payments. The activities and data differ. So does the language teams use to describe the work. Martin Fowler's [introduction to domain-driven design](https://martinfowler.com/bliki/DomainDrivenDesign.html) is a good place to start.

If a business domain is too broad for one team to support, you could organize DBA teams around [bounded contexts](https://martinfowler.com/bliki/BoundedContext.html) instead. A bounded context is a boundary within which a domain model and its language are consistent.

I recommend a domain-level team when the contexts share substantial data management work or need frequent coordination. Use narrower boundaries when the domain's size or ownership means you need to draw brighter lines. In the other direction, one team could support multiple smaller business domains. Either way, size the team to cover production support and succession, with junior and senior members.

How big is big enough? For its site reliability engineering (SRE) teams, Google's [Being On-Call](https://sre.google/sre-book/being-on-call/) chapter assumes a primary and a secondary engineer on call in week-long shifts, and caps on-call duty at a quarter of each engineer's time. That gets Google to a minimum of eight engineers for a single-site rotation, or six per site across two sites. Your numbers will differ, but the point holds. If you don't plan for a reasonable rotation, people will burn out and quit.

Before I was a DBA, I spent years effectively on call 24 x 7 x 365. It was difficult. I would not wish that on anyone else.

> Don't build a DBA team so small that a few people are always on call, especially one supporting hundreds of engineers.

### Guarding the Boundaries

One benefit of a domain-level DBA team is that good design often requires domain knowledge. Your DBA team needs to know your database platform, but helping you avoid issues also means knowing your data model. Platform knowledge tells them what the database can do. Domain knowledge tells them what your data should do.

They can help you avoid design decisions that lead to unnecessary coupling. For example, avoid foreign keys, triggers, stored procedures, and direct joins across domains and bounded contexts. That makes it easier for teams to deploy independently.

If billing has a trigger that reads a shipping table, shipping can't safely rename a column without checking with billing. One team's schema change becomes work for two teams that may be in completely different parts of your organization.

Avoiding coupling is about the data, not the database server per se. The trouble is data tied across domains, like that billing trigger. Independent domains don't always need their own installations, especially on large systems like the Mainframe: shipping and billing can share a Db2 subsystem.

What matters is whether one team can change its model without surprising the other, and whether one can hurt the other's performance. As Chris Richardson's [Database per service](https://microservices.io/patterns/data/database-per-service.html) pattern puts it, "You do not need to provision a database server for each service."

Even with microservices, consider what belongs together on smaller systems like PostgreSQL. Keep each domain's data on one server rather than splitting it. If that's too big, keep each bounded context together. You can break it up later if you need to; just don't assume you must.

You may also have an older data model with shared data you now want to break into bounded contexts. It may predate domain-driven design. Domain DBAs can be indispensable here because they either understand the current model or can review the database catalog tables to find dependencies your developers may miss. Those database-level ties often aren't visible in your application's code.

When you do break things up, your DBAs will also be key in designing and writing the database conversion to split, move, or combine data. Even if you have a dedicated data movement team, your DBAs can help you get the design right and uncover gotchas.

Another benefit of a domain DBA team: when product team boundaries shift, it doesn't have to. It already works across those teams.

### When Product Teams Own Their Databases

DORA's research on [loosely coupled teams](https://dora.dev/capabilities/loosely-coupled-teams/) favors teams that can change and deploy their systems on their own. So could a product team own its database without a DBA team? Sometimes, yes, if it builds its own data management skills. The developers who write the code know their data. Nobody waits in another team's queue. I think that can be the right call for a small product with one database on a platform the team already knows.

Where does that break down at scale?

1. **Sprawl:** each team builds its own databases, pipelines, and tools.
2. **Inconsistent controls:** skill levels vary, so patching, security, backup, and recovery testing vary too. That becomes a compliance, performance, and resilience risk. Under rules such as HIPAA or Sarbanes-Oxley, mismanaged data can also be a legal risk.
3. **Orphaned databases:** nobody clearly owns databases on platforms the product teams don't know, such as the Mainframe. Your team may not even know how to log in.
4. **Single points of failure:** one person becomes the team's only data specialist. What does an on-call rotation look like within one team?
5. **Hiring:** it's hard to find people with deep data management _and_ development experience for every team. When you do, they can get pigeonholed into only the data work.

## Domain-Aligned Data Management

Domain-aligned DBA teams bring related work together, make consistent practices easier, and can be large enough for production rotations and career growth. I'll call this the domain DBA model.

The downside is coordination. Your domain DBAs should work with your product teams to make the process as smooth as possible, but it isn't free. You also need a team large enough that it doesn't slow product teams down.

[DORA's database change management research](https://dora.dev/capabilities/database-change-management/) found that teams do better at continuous delivery when they:

- Version database changes alongside application code.
- Discuss proposed changes with the people who run the production database.
- Track which changes each environment has, so everyone, DBAs included, can see what's coming.

DORA also warns that teams who change how they deliver database changes without consulting the DBA team are likely to face resistance. Involve your DBAs from the start.

If you choose domain DBA teams, decide early how they'll work with product teams: what product teams can do on their own, and which changes need a DBA's review. I'll come back to review below. [Part 4](/blog/2026/dba-work-boundaries/) draws the rest of the boundaries.

### DORA on the Mainframe

DORA's [loosely coupled teams](https://dora.dev/capabilities/loosely-coupled-teams/) page says, "It's possible to achieve these outcomes with mainframe technologies," but leaves the how to the reader. DORA isn't wrong. No general practice can account for every shop's platform choices.

DORA's database change management page, above, has more database detail. It assumes migration scripts. One technique it describes is the parallel change pattern, where the application writes to both columns while the data migrates gradually. You could use that pattern with Db2 on the Mainframe too, but neither page says what a Mainframe schema change involves.

On Db2 for z/OS, a schema change is often more than DDL. You may need to rebind the programs that use the table and run utilities, usually as JCL batch jobs. You may also have to choose between a fast change and keeping the table available. Even Mainframe developers may not have run those utilities. A Java or Python developer from another platform is even less likely to have.

<details>
<summary>What a Db2 for z/OS schema change can involve</summary>

Some changes stay pending until a `REORG` materializes them, which can invalidate dependent packages until they're rebound. Large conversions often run faster as an `UNLOAD` and `LOAD`, at the cost of availability: with `LOAD REPLACE SHRLEVEL REFERENCE`, applications can read the table but not update it until the load finishes. These steps usually run as JCL, written by hand or generated by a change management tool.

</details>

### One Process, Every Platform

Easier DDL deployment also doesn't remove the DBA's work. On one internal platform I worked on, our tools could have let developers deploy PostgreSQL DDL themselves, without DBAs. We still kept DBAs in the process, because running the DDL was the easy part. The DBAs supported data design, made sure changes followed enterprise standards, and made sure data landed on the right platform for the domain: PostgreSQL or Db2. The Db2 DBA team picked up support for both databases from an Application DBA point of view.

This worked, but I learned one thing along the way. Our request processes were similar, but each platform had its own path. That wasn't ideal. Even when the automation behind them differs, keep the way teams ask for a change the same on every platform. Then automate each platform as far as its tools allow.

> Give teams one way to ask for a database change, whatever the platform. Let the automation behind it differ.

### Who Reviews a Change and When?

Whatever your migration tool (Flyway, Liquibase, JCL, or BMC Change Manager), aim for a fully automated deployment process. This should be true whether or not a DBA is involved in deployment.

I'm going to make my DBA friends cringe: consider self-service tools for deployments to test, at least. For simple, non-impactful changes **to test**, can you let product teams deploy them with automated tooling?

_This is only safe with tooling_ that blocks things like `TRUNCATE`, `DROP TABLE`, or `DROP COLUMN`. A migration linter can flag many risky changes before they run. Consider whether you can also enforce standards like naming conventions and take backups around deployment.

If you're troubled by this, consider what you're protecting. Is it the data, the product team's time, or delivering changes efficiently and safely? What would you have to automate to make it safe?

Don't lose the work the DBA used to do by hand, either. If your deployment tools don't update the data catalog when a column is added, name the person who will (and then automate it).

### Example: Adding a Column

Say billing adds an optional invoice reference. The new column gets a default value when it's added. A tool supported by the DBA team or a platform team inspects the change. If it's non-impactful, the tool deploys it **to test** and notifies the DBA team. Another option is to send the DBA team a review request. A DBA then deploys it with one click.

The point is that simple changes are easier to communicate as code. Testing can also start sooner. That's even easier now that AI coding assistants can draft simple changes.

The DBA still does the most important part, protecting the data, by reviewing the change **before production**. That avoids situations where _data might be lost or corrupted_. They'll also see whether the design is sound, whether there could be performance issues, and whether related tables tied through triggers need changes too.

In this example, the DBA is a peer who can ask for a correction, not a gatekeeper billing waits on to start testing. But whatever process you choose, you should make sure everyone understands who to talk with to get things done.

### Who Approves a Change?

Once review and testing are done, who approves the change for production?

DORA's research on [streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/) supports keeping approval close to the team. It found that approval by people outside the team, such as a change advisory board, hurts software delivery performance. It also found that approvals work best through peer review during development, backed by automated checks. A DBA who reviews the change as a peer fits that approach, though your organization may still require the product team's manager to approve it too.

In the domain DBA model, the product team's manager is accountable for the change and its effect on the business, including database changes made on the product team's behalf.

Why? In the end, the product team has to confirm the change works for its application.

The DBA team's manager is accountable for their team's due diligence, safe deployments, and compliance deadlines. They also approve changes the DBA team makes on its own behalf.

### An Enterprise Team and a Guild

Domain DBA teams can drift apart on standards. Decide at the enterprise level which rules need governance: naming and data classification, encryption, access reviews, backup and retention, and recovery testing. Those rules belong to the enterprise, not to any single DBA team. A DBA team may still help write them.

I'd give them to a small enterprise DBA team that stays hands-on. It owns the standards, compliance, and other enterprise database work. It also owns any shared DBA tooling the platform doesn't provide, and picks up business domains too small for their own DBA team.

The enterprise team should also run a DBA guild, or community of practice. There, DBAs from every domain share patterns, review standards, and spread what one team learned the hard way. Stewarding the guild is a good growth opportunity for a senior DBA.

### Database Reliability

One other role to consider is the Database Reliability Engineer (DBRE). Laine Campbell and Charity Majors' [Database Reliability Engineering](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) describes DBREs applying site reliability engineering practices to databases: automating work once across databases, enabling self-service, and working alongside software engineers. It sits closer to the platform than to a domain. In [SFIA](https://sfia-online.org/en/about-sfia) terms, a DBRE looks like SFIA's [site reliability engineer profile](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) plus [database administration](https://sfia-online.org/en/sfia-9/skills/database-administration). That's another reason it fits with the platform team.

## The Big Picture

[![Shipping and billing each have three product teams and one domain DBA team. Architects work across domains. An enterprise DBA team owns standards and compliance and supports small domains. Both product teams and DBAs use shared platform services directly.](/images/dba-roles/horizontal-data-teams.svg)](/images/dba-roles/horizontal-data-teams.svg)

_Figure 1. Architects guide system and data architecture. Product teams handle application work; one DBA team per domain handles data design, change review, and database support. An enterprise DBA team owns standards, compliance, and enterprise work. It also supports domains too small for their own DBA team. Both product teams and DBA teams use the shared platform directly for common infrastructure and tools._

> **Centralize the platform, federate the data work.** Keep shared platforms and standards at the enterprise level. Deliver data design, changes, and support through business-domain teams.

Next: [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/).

## Links

- [Do We Still Need DBAs? A Series on Database Roles](/blog/2026/dba-roles-series/) - the introduction to the series
- [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/) - part 1, the work behind the titles
- [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/) - part 2, hiring, transferable skills, and career paths
- [Where DBA Work Starts and Stops](/blog/2026/dba-work-boundaries/) - part 4, which tasks belong to DBAs, product teams, and the platform
- [DBA Role Series: Sources and Methods](/blog/2026/hiring-dbas-methods/) - data, charts, and scripts behind the series
- [Prepare, Investigate, Report](/blog/2023/prepare-investigate-report/) - how developers and database teams work together day to day
- [Where the Collapsed Lifecycle Breaks](/blog/2026/collapsed-lifecycle/) - why recovery needs someone who owns the data, and why you cannot automate accountability
- [The 3C Vacation Test](/blog/2023/3c-vacation-test/) - capability, confidence, and capacity as a check on single points of failure
- [Bridging the Knowledge Chasm](/blog/2025/bridging-knowledge-chasm/) - keeping institutional knowledge when experienced people leave
- [Legacy Teams](/blog/2025/legacy-teams/) - why teams supporting current systems, including the Mainframe, belong in modernization
- [Domain-Driven Design - Martin Fowler](https://martinfowler.com/bliki/DomainDrivenDesign.html) - a short introduction to domain-driven design
- [Bounded Context - Martin Fowler](https://martinfowler.com/bliki/BoundedContext.html) - how bounded contexts divide a large domain model
- [Data Mesh Principles and Logical Architecture - Zhamak Dehghani](https://martinfowler.com/articles/data-mesh-principles.html) - domain ownership for analytical data, the counterpart to this post's operational focus
- [Database per Service - Chris Richardson](https://microservices.io/patterns/data/database-per-service.html) - keeping each service's data private without a database server per service
- [Db2 13 LOAD utility options - IBM](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=load-syntax-options-control-statement) - SHRLEVEL REFERENCE and shadow copies for LOAD REPLACE
- [Changes That Invalidate Packages - IBM](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=applications-changes-that-invalidate-packages) - including materializing pending changes with REORG
- [Conway's Law - Martin Fowler](https://martinfowler.com/bliki/ConwaysLaw.html) - why systems mirror team structure, and the inverse Conway maneuver
- [Database Change Management - DORA](https://dora.dev/capabilities/database-change-management/) - research-backed practices for delivering database changes
- [Streamlining Change Approval - DORA](https://dora.dev/capabilities/streamlining-change-approval/) - why peer review and automated checks beat external approval boards
- [Loosely Coupled Teams - DORA](https://dora.dev/capabilities/loosely-coupled-teams/) - DORA on architecture, including Mainframe technologies
- [Being On-Call - Google SRE Book](https://sre.google/sre-book/being-on-call/) - on-call staffing guidance for SRE teams
- [Evolutionary Database Design - Pramod Sadalage and Martin Fowler](https://martinfowler.com/articles/evodb.html) - the case for DBAs working closely with developers
- [Database Reliability Engineering - Laine Campbell and Charity Majors](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) - SRE practices applied to databases
- [About SFIA](https://sfia-online.org/en/about-sfia) - the Skills Framework for the Information Age
- [SFIA 9 skills for role families and job titles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) - the illustrative site reliability engineer profile
- [SFIA 9 Database Administration](https://sfia-online.org/en/sfia-9/skills/database-administration) - the database skill a DBRE adds

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
