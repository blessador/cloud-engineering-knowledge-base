---
title: "Data Protection Laws"
source: "DEV.to"
author: "blessador"
canonical_url: "https://dev.to/blessador/data-protection-laws-427c"
published_at: "2026-12-18T08:11:46Z"
description: "Before you start developing an application or deploying infrastructure for a client, have you..."
tags:
  - "privacy"
  - "security"
  - "softwareengineering"
cover_image: "https://media2.dev.to/dynamic/image/width=1000,height=420,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fj2wxswx51fbprnfpb7gy.png"
---

# Data Protection Laws

Before you start developing an application or deploying infrastructure for a client, have you...

> Originally published on [DEV.to](https://dev.to/blessador/data-protection-laws-427c).

Before you start developing an application or deploying infrastructure for a client, have you considered the data protection laws that apply in the region where that application will operate?

This is something technology professionals should take seriously, especially with the growing adoption of AI applications.

As developers, Cloud Engineers, DevOps Engineers and Solution Architects, we often focus on architecture, performance, scalability, security and availability. But there is another important question we sometimes overlook: **Are we building and deploying this application in compliance with the data protection regulations that govern our client's business?**

## Why Does Data Protection Matter?

Every application handles data in one form or another. This could be customer names, email addresses, financial records, health information, business transactions or other personal information.

How that information is collected, processed, stored, transferred and eventually deleted matters.

In Nigeria, for example, the Nigeria Data Protection Act (NDPA) 2023 establishes the legal framework for protecting personal data, with the Nigeria Data Protection Commission (NDPC) responsible for its implementation and enforcement.

The 2025 General Application and Implementation Directive (GAID) further provides guidance on how organisations should implement the Act.

These regulations are not just concerns for legal departments. They have direct implications for how we design, build and deploy software.

## What Does This Mean for Cloud and AI Professionals?

Consider a Nigerian business that wants to build an AI-powered application to analyse customer records and generate business recommendations.

Where will the data be stored? Will it be sent to a third-party AI service? Who can access it? How long will it be retained? Does the customer understand how their information will be used?

These questions should influence technical decisions from the beginning.

For Cloud Engineers, this means understanding data storage locations, access controls, encryption, backups and cross-border data transfers.

For AI Developers, it means paying attention to the personal information used for training, prompts, inference and automated decision-making.

Using AWS, Azure, Google Cloud or an external AI API does not automatically make an application compliant. Data transferred outside Nigeria must have an appropriate legal basis and safeguards under the NDPA.

## The Benefits and Challenges of Compliance

Understanding and implementing data protection requirements comes with clear benefits:

- **Customer trust:** People are more confident using applications that respect their privacy.
- **Reduced legal exposure:** Proper compliance helps organisations avoid regulatory penalties and unnecessary legal risks.
- **Better security practices:** Privacy considerations encourage stronger access controls, encryption and responsible data handling.
- **Business opportunities:** Demonstrating compliance can improve an organisation's credibility when working with clients and partners.

However, compliance also introduces challenges.

It can increase development costs, require additional documentation, involve legal and compliance experts, and introduce restrictions that influence architectural decisions. Some projects may also require additional risk assessments before processing begins.

But these challenges are better addressed during planning than after an application has been deployed.

## What Should Technology Professionals Do?

Before development begins, understand what type of data the application will process and which regulations apply.

Consider data protection during requirements gathering and architecture design, not just during deployment.

Some practical measures include:

- Apply privacy by design and collect only the data the application genuinely needs.
- Implement appropriate encryption and access controls.
- Understand where data is stored and whether it crosses international borders.
- Establish clear data retention and deletion policies.
- Conduct a Data Protection Impact Assessment (DPIA) where required.
- Understand the responsibilities of third-party cloud and AI service providers.

Data protection should be a shared responsibility between developers, engineers, architects, business owners and compliance professionals.

## Bringing it together

Building an application that works is important. Building one that scales, performs securely and protects the people whose data it handles is even more important.

As technology professionals, we should not only ask whether an application can be built and deployed. We should also ask whether it should be built and deployed the way we have designed it.

**Good engineering is not just about what technology allows us to do; it is also about understanding the responsibility that comes with using it.**
