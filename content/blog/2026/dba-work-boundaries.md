---
title: "Where DBA Work Starts and Stops"
description: "Which database work belongs to domain DBAs, product teams, and the shared platform, from architecture through recovery."
author: "Chris Grobauskas"
date: "2026-12-08T00:00:00Z"
started: "2026-11-21"
tags:
  - Database
  - DBA Roles
  - Mainframe
  - Leadership
  - Teams
  - Architecture
  - Database Collaboration
draft: false
---

Who should own a stored procedure: the developers who wrote the business rule, or the DBA who gets paged when it locks a table?

In [part 3](/blog/2026/dba-teams-business-domains/), we put DBAs on domain-aligned teams, gave standards and small domains to an enterprise DBA team, and gave infrastructure to platform teams.

Where do the boundaries lie between these groups?

<!-- more -->

This post walks through the work, from architecture to the platform. It draws a line around each piece.

## The Data Work

A domain DBA team should be able to carry data work from design through implementation and production support, without handing it off at every step. That doesn't mean every DBA must be an expert in every task.

### Data Architecture and Design

Many architecture and system design questions don't need a DBA to drive them. Think of how to split a system into services, or how those services talk to each other. An architect or an engineer on the product team should lead that work. That includes event-storming sessions (workshops that map a business process as a series of events) and defining bounded contexts.

Consult a DBA on the data questions, but being a DBA isn't an architecture or system design role. If you regularly need a DBA deeply involved in architecture, that's a sign you may need a Data Architect or [Staff+](https://staffeng.com/) Engineer.

Some organizations have a separate data modeler who hands a logical model to the DBA. I'd rather not split the work. If I'm going to support a design in production, I need to understand why we chose it. The domain DBA does the logical and physical design with the product team directly.

DBAs also apply data controls, from naming and relational design standards to regulatory requirements for data protection and recovery. Automate as much of that as you can.

### Business Logic

Code that runs inside the database is a gray area. Should DBAs support it?

I'd keep most business logic outside the database. But performance needs may call for stored procedures or functions, for example to avoid excessive round trips between the application and the database. Procedures may be written in SQL PL, PL/pgSQL, PL/SQL, or even COBOL.

The product team should own stored procedures that hold a lot of business logic, or pull that logic back into the application layer. Schema changes always get DBA review before production ([part 3](/blog/2026/dba-teams-business-domains/#who-reviews-a-change-and-when)). For procedure logic, DBA review can depend on the risk or on policy.

### Triggers

Triggers are different: DBAs should always own them. A trigger fires on every change it's defined for. It's part of the database and can protect data or populate dependent tables. If the trigger needs a simple procedure to call, the DBA team can own it directly. When a trigger calls a procedure with a lot of business logic, though, the product team should still own that procedure. The DBA reviews it so both teams know about changes.

Whoever owns the code, make it visible to both teams. You can't account for logic you don't know exists. I've written about how that plays out in [Database Contention Is an Application Problem](/blog/2023/database-contention/), where a DBA's trigger and a product team's change conflict and neither team can see why.

Keep database logic in source control where both teams can see it. If several products share a procedure, try to break that coupling. If you can't, at least give it one owner. Also give teams a way to check impact. Even a list of procedures and the objects they use helps, if your deployment pipeline keeps it current.

### Access and Grants

Who should be able to read or change the data? The product team knows who needs access. The domain DBA team often manages the grants with them.

Access reviews should work the same way in every domain. The enterprise DBA team helps to set the standards, but tooling for grants and review should be provided at a platform level.

The hard part is that access rules may vary by domain and application, including what needs to be restricted. If one platform tool can't handle that, build the tooling at the highest level that can still enforce consistency. That should be no lower than a domain. I'm not trying to make this sound simple. But without consistent tools to automate access management, you're asking for outages whenever a change needs new grants. Or worse, a data breach.

Some organizations give grants to a security team instead. That might be OK, but the grant automation still needs to run in your database deployment pipelines.

### Production Support

Beyond design and implementation, DBAs tune indexes and queries and help developers improve SQL performance. They diagnose database issues, including those caused by application design. They also use monitoring, alerting, and observability tools to identify performance regressions. This is what I mean by supporting a data model and product teams in production.

If your platform team includes Database Reliability Engineers (DBREs), they share this work across domains. For example, they can build the monitoring and automation your DBAs use. On shared systems like the Mainframe, platform teams such as system programmers or performance teams should also watch how database work affects everything else running there.

### Recovery

DBAs are responsible for recovery from data loss: managing backups and recovery procedures, and regularly testing that backups can be restored. Recovery requirements are usually stated as a recovery point objective (RPO, how much data you can afford to lose) and a recovery time objective (RTO, how long you can afford to be down).

Consider whether your platform team can provide common tooling for backup, disaster recovery, and recovery from cyber incidents. The enterprise DBA team sets the minimum standards for backup retention and recovery testing.

Take billing. The platform team can own the restore tooling, but the billing DBAs run the restore and check that the data itself is consistent. The billing team still has to prove it can issue correct invoices afterward.

> Some backups need more than the minimum. Even when a platform team owns that tooling, product teams and DBAs still need to help set backup requirements and review the system after any recovery.

### Disaster Recovery

Disaster recovery for an entire site is different. It needs to be an enterprise-managed process, usually part of business continuity planning. A business impact analysis sets each system's recovery objectives and the order systems come back in. Recovery often depends on platform-specific tools that several teams own, such as storage replication. Test regularly at an enterprise level. Include failing back to the original site.

DBAs still have a role. They make sure the database requirements are known and the database steps are in the recovery runbook. During a test or a real disaster, they confirm each database recovered to a consistent point.

## Platform Support and Tools

I wouldn't ask each business domain to install Db2 on its own Mainframe or build its own Aurora provisioning tools. Those are shared platform activities that take different expertise. Give each database platform a platform team to own provisioning, installation, upgrades, and other platform-level support. It can include database system administrators (DBSAs), DBREs, and, on the Mainframe, system programmers.

## Who Does What

Here's the whole split in one picture.

[![Five roles across eleven work areas. The architect does hands-on work in domain design and advises on logical and physical design. The product team does hands-on work in domain design, database logic, and query tuning, and advises on logical and physical design, schema changes, grants, and recovery. The domain DBA does hands-on work in logical and physical design, schema changes, database logic, tuning, grants, maintenance, and recovery, advises on domain design, and takes part in governance and the guild. The enterprise DBA team does hands-on work in governance, standards, the DBA guild, and access standards, and covers small domains hands-on, from logical and physical design through recovery. The platform team, which includes database system administrators (DBSAs), DBREs, and system programmers, does hands-on work in access tooling, maintenance, backup tooling, installation, and platform support, advises on tuning, and takes part in governance.](/images/dba-roles/database-role-spectrum.svg)](/images/dba-roles/database-role-spectrum.svg)

_Figure 1. Who does what in the domain DBA model, from design to the platform. A mark shows participation, not sole accountability._

These boundaries are fluid. Your shop may draw them differently.

## So, Do We Still Need DBAs?

Yes, I think you do. The U.S. Bureau of Labor Statistics may be right that DBA jobs won't grow. But the work isn't going away. The Cloud took over a lot of installation and patching.

Someone still has to design the databases, review changes before production, protect the data, and prove recovery works. That's DBA work, whatever you call it.

I'd put DBAs in a business domain. They review changes as peers rather than gatekeepers and learn more than one platform. Installation stays with the platform teams. A small enterprise DBA team sets the standards and fills the gaps.

> Centralize the platform, federate the data work.

If no one in your organization has the DBA title, find who's doing this work today. Whoever it is, do they have the time, training, and authority to do it well? Do they have a path to grow?

## Links

- [Do We Still Need DBAs? A Series on Database Roles](/blog/2026/dba-roles-series/) - the introduction to the series
- [DBA, Database Engineer, or Data Engineer?](/blog/2026/hiring-dbas-titles-skills/) - part 1, the work behind the titles
- [Hiring and Growing DBAs Across Platforms](/blog/2026/hiring-growing-dbas-across-platforms/) - part 2, hiring, transferable skills, and career paths
- [Organizing DBA Teams Around Business Domains and Platforms](/blog/2026/dba-teams-business-domains/) - part 3, domain DBA teams and shared platform teams
- [DBA Role Series: Sources and Methods](/blog/2026/hiring-dbas-methods/) - data, charts, and scripts behind the series
- [Database Contention Is an Application Problem](/blog/2023/database-contention/) - how business logic split between DBA and product teams causes silent conflicts
- [Where the Collapsed Lifecycle Breaks](/blog/2026/collapsed-lifecycle/) - why recovery needs someone who owns the data
- [Scripts and data](https://github.com/chrisgrobauskas/chrisgrobauskas.github.io/tree/main/code/dba-job-titles) - the script that draws Figure 1, with rebuild instructions
- [Staff Engineer: Leadership beyond the management track - Will Larson](https://staffeng.com/) - guides and stories on Staff+ engineering roles
- [Database Reliability Engineering - Laine Campbell and Charity Majors](https://www.oreilly.com/library/view/database-reliability-engineering/9781491925935/) - SRE practices applied to databases

**Disclosure:** Generative AI tools were used to edit this article. The author has reviewed the final copy and takes full responsibility for its content.

**Disclaimer:** This article is based on my _personal_ observations. The views are my own, not those of my employer.
