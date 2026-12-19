---
title: "Resume"
description: "Chris Grobauskas"
author: "Chris Grobauskas"
date: "2026-12-19"
layout: "single"
ShowToc: false
---

## Professional Profile

> Technology engineer with 26 years on one of the largest Property and Casualty (P&C) claim systems in the world, leading and building through three platform generations and three major migrations. My background spans development, data, infrastructure, and architecture. I helped sunset a distributed HP-UX platform, and I'm now modernizing a large JEE enterprise system backed by Mainframe Db2.
> 
> I set data strategy, sequence migrations to business outcomes, and turn deep system knowledge into maps, practices, and tools other engineers can use.

## Experience

### State Farm · Bloomington, Illinois, United States

#### Senior Technology Engineer · 2024 - Present

First formal technical leadership role. Technical leader on the claim system modernization, setting technical direction across the claims organization and influencing enterprise Mainframe strategy.

- Co-lead data modernization across the entire claims organization (100 teams) and serve on the core team driving modernization beyond it: set the data strategy for migrating business-critical claim data while core systems stay in production, and align teams on sequencing and dependencies to reduce migration risk.
- Helped stand up a new quality engineering team: partnered with senior leaders to define its initial mandate and testing strategy to support both routine releases and the shift toward agent-driven development.
- Run experiments, proofs of concept, and product evaluations, including hands-on development with AI coding agents (Claude Code, Codex, GitHub Copilot) using tests and review as guardrails. Results inform tradeoff decisions for senior leadership and shape other teams' research into agentic development and modernization.
- Selected for an enterprise virtual team that evaluates and prioritizes Mainframe modernization initiatives, contributing cross-platform depth to assess feasibility and risk.
- Drove high availability, performance, and operational readiness improvements across the production claim system, including serving as a technical consultant on a WebSphere 8.5 to Liberty migration.
- Led incident response for major production outages, coordinating multiple teams to restore service quickly and driving follow-up fixes to prevent recurrence.
- Develop engineers and emerging technical leaders across teams outside my reporting line: bring new engineers up to speed with system and data overviews, and share lessons from past migrations with application and architecture teams.

#### Lead Data Engineer · 2022 - 2024

*Core Team Member on Enterprise Systems Modernization Efforts*

- Automated the Db2 to Postgres schema migration: developed a Python program to convert the DDL for 24,000 Db2 tables to Postgres. Collaborated with enterprise data enablement teams to evaluate vendor tools for schema migration.
- Replicated billions of rows of legacy data from z/OS Db2 to Aurora Postgres with zero downtime using Qlik Replicate, giving the team an early environment to experiment with Aurora Postgres.
- Designed how to split 24,000 tables into replication tasks by change volume to keep read-replica latency under target, and refined the design with the vendor to reduce load on the source system.
- Implemented GitLab CI pipelines and Flyway to automate DDL deployment for Aurora Postgres, so every environment got the same DDL the same way.
- Led diagnosis of complex production issues spanning application, data, and infrastructure boundaries, and turned findings into lasting fixes.
- Mentored other engineers and led technical discussions across the team.
- Presented at area, guild, and cloud summit meetings to share knowledge and best practices.

#### Data Analyst - Database Administrator · 2016 - 2022

*Db2 and Postgres Database Administrator specializing in automation, performance tuning, and data migration*

- Worked closely with application developers and Db2 performance teams to implement database changes, tune query performance, and resolve performance issues, and supported Postgres changes and application debugging in test and production.
- Managed a Db2 production environment of over 24,000 tables across 30 Db2 subsystems, including High Availability Parallel Sysplex Db2 Data Sharing Groups.
- Developed and executed data migration jobs during a hardware sunset project, reducing the production hardware footprint for High Availability Sysplex systems by 33% for claims data.

#### Software Developer · 2010 - 2016

*Team Lead for Enterprise Claim System (ECS) Print/Fax Application | Server Type Owner for ECS File Share Server*

- Supported a JEE application that managed the printing, bundling, and delivery of prints and faxes for one of the world’s largest P&C claim systems.
- Automated delivery of claim file documents to corporate and legal offices.
- Worked on an enterprise print consolidation effort that enabled the use of enterprise printers by the ECS application to increase security and cost efficiency.

*Enterprise Claim System (ECS) Program*

- Led the effort to shut down over 200 data flows before conversion, driving discussions across multiple application teams to create a system-wide plan.
- Contributed to the ECS Data Conversion Project by writing data extract jobs and finding and cleaning up data quality issues before migration.
- Enhanced the legacy Claim Service Record (CSR) architecture to allow a sandboxed, read-only mode after migration, so users could safely access pre-conversion data without retraining and the data could not be updated or leave the system.

#### System Analyst · 2000 - 2010

*Architecture Design Team | Team Lead for Claim Service Record (CSR)*

- Served on the architecture design team for nearly a decade, functioning as architect and consultant for requirements, design, and code reviews across all CSR projects from 2004 onward. CSR was a large distributed system with its own screen presentation layer, transaction manager, remote procedure call (RPC) libraries, and data movement framework.
- Led the architecture, data movement, and application security teams and owned the code for those components, serving as the central point of contact for system audits, security reviews, and performance.
- Oversaw a mostly external support team for legacy CSR, providing quality control as one of only 10 State Farm employees in it.
- Served on the core team for the HP CSR port project to re-platform to HP-UX, and on server clustering that reduced the server footprint by 40% and added a second centralized cluster for catastrophe capacity.
- Developed a JDBC-based distributed query tool, enabling ad-hoc reports on 300 nightly backup databases with no production impact while allowing reports for business to run during the day.

## Skills

- **Data:** Db2 for z/OS · Postgres · Aurora Postgres · Data modeling · CDC and replication (Qlik Replicate) · Flyway
- **Development and delivery:** Python · Java · SQL · AWS · Terraform · GitLab CI
- **AI-assisted engineering:** Claude Code · Codex · GitHub Copilot · Agentic development with tests and review as guardrails
- **Writing:** [grobauskas.com](https://www.grobauskas.com), on modernization, DBA roles, and AI-assisted engineering

## Education

### The American College of Financial Services, Bryn Mawr, Pennsylvania · 2010

- Chartered Financial Consultant (ChFC)

### Indiana State University, Terre Haute, Indiana · 2000

- B.S. Management Information Systems, minor Computer Science
    - Graduated Magna Cum Laude
