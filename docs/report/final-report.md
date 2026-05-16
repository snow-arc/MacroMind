# MacroMind: AI-Powered Nutrition & Fitness Tracking System

**Graduation Project Report**

Submitted to the Department of Computer Science  
Faculty of Computer and Information Technology  
Jordan University of Science and Technology

In Partial Fulfillment of the Requirements for the Degree of  
Bachelor of Science in Computer Science

**By:**

Ahmad Raed Alqahwaji — 159771  
Qais Mohammad Momani Hatahet — 158684  
Mohammad Thrar Ibrahim Al-Qasrawah — 161319

**Supervised by:** Dr. Farah Al-Shneik

**Academic Year:** 2025 – 2026

---

> **Note for document preparation:** Mermaid diagrams embedded in this file render automatically on GitHub. For the Word submission, open each diagram on GitHub, screenshot it, and insert it into the corresponding figure placeholder.

---

## Intellectual Property Rights Form

*[Attach the signed JUST IP Rights Form — نموذج حقوق الملكية الفكرية — physically to the submitted copy.]*

---

## Abstract

MacroMind is a full-stack web application that integrates intelligent nutrition tracking, AI-powered food recognition, and strength performance monitoring into a unified platform. The system targets individuals who seek a structured, data-driven approach to managing both their dietary habits and physical conditioning, a combination that existing consumer applications address only partially.

The architecture follows a five-layer polyglot microservices model. A React-based single-page application communicates exclusively through a Node.js API gateway that enforces authentication, rate limiting, and circuit-breaking before forwarding requests to downstream services. Authentication and session management are handled by a dedicated Node.js service using JWT access tokens paired with Redis-backed refresh tokens. Business logic for nutrition and strength tracking runs in a FastAPI service written in Python, chosen for its native asynchronous support and seamless interoperability with the AI layer. A separate Python service performs food image classification using EfficientNet-B3, a convolutional neural network fine-tuned on the Food-101 dataset of 101,000 images spanning 101 food categories, achieving an estimated top-1 accuracy of approximately 87 percent. Repeated inference on visually similar images is eliminated through perceptual hashing stored in Redis, reducing average response latency for cached requests from six seconds to under 50 milliseconds.

The strength monitoring module records resistance training sessions and derives estimated one-repetition maximums using the Epley formula. The system tracks strength progression over time, computes strength-to-body-weight and strength-to-lean-muscle-mass ratios using InBody body composition data, identifies muscular imbalances across major movement patterns, and generates personalized nutritional and training recommendations that cross-reference workout performance with daily macronutrient intake.

This document presents the complete requirements analysis, architectural decisions, data modeling, and system design specifications produced during the first phase of the graduation project.

---

## Table of Contents

- [Abstract](#abstract)
- [List of Tables](#list-of-tables)
- [List of Figures](#list-of-figures)
- [Chapter 1: Introduction](#chapter-1-introduction)
  - [1.1 Overview](#11-overview)
  - [1.2 Motivation](#12-motivation)
  - [1.3 Problem Statement](#13-problem-statement)
  - [1.4 Objectives](#14-objectives)
- [Chapter 2: Review of Related Literature](#chapter-2-review-of-related-literature)
  - [2.1 MyFitnessPal](#21-myfitnesspal)
  - [2.2 Cronometer](#22-cronometer)
  - [2.3 Strong App](#23-strong-app)
  - [2.4 Lose It!](#24-lose-it)
  - [2.5 Comparative Summary](#25-comparative-summary)
- [Chapter 3: Analysis and Design](#chapter-3-analysis-and-design)
  - [3.1 Requirements Gathering](#31-requirements-gathering)
  - [3.2 Functional Requirements](#32-functional-requirements)
  - [3.3 Non-Functional Requirements](#33-non-functional-requirements)
  - [3.4 System Architecture and Technology Stack](#34-system-architecture-and-technology-stack)
  - [3.5 System Modeling](#35-system-modeling)
  - [3.6 User Interface Design](#36-user-interface-design)
- [References](#references)
- [Appendices](#appendices)

---

## List of Tables

| Table | Description | Page |
|---|---|---|
| 2.1 | Comparative analysis of existing nutrition and fitness applications | — |
| 3.1 | Functional requirements: User Authentication (FR-1) | — |
| 3.2 | Functional requirements: User Profile and Goals (FR-2) | — |
| 3.3 | Functional requirements: Food Database (FR-3) | — |
| 3.4 | Functional requirements: Manual Meal Logging (FR-4) | — |
| 3.5 | Functional requirements: Daily Dashboard (FR-5) | — |
| 3.6 | Functional requirements: AI Food Scanner (FR-6) | — |
| 3.7 | Functional requirements: Meal History (FR-7) | — |
| 3.8 | Functional requirements: Analytics (FR-8) | — |
| 3.9 | Functional requirements: API Gateway (FR-9) | — |
| 3.10 | Functional requirements: Strength Monitoring (FR-10) | — |
| 3.11 | Non-functional requirements | — |
| 3.12 | Database schema — users | — |
| 3.13 | Database schema — user_profiles | — |
| 3.14 | Database schema — food_items | — |
| 3.15 | Database schema — meal_logs | — |
| 3.16 | Database schema — ai_predictions | — |
| 3.17 | Database schema — workout_logs | — |
| 3.18 | Database schema — strength_records | — |

---

## List of Figures

| Figure | Description | Page |
|---|---|---|
| 3.1 | System architecture diagram | — |
| 3.2 | Use case diagram | — |
| 3.3 | Activity diagram — AI food scanning flow | — |
| 3.4 | Activity diagram — Strength monitoring logging flow | — |
| 3.5 | Sequence diagram — User login flow | — |
| 3.6 | Sequence diagram — AI scan and meal logging flow | — |
| 3.7 | Class diagram | — |
| 3.8 | Entity-relationship diagram | — |
| 3.9 | Wireframe — Main dashboard | — |

---

## Chapter 1: Introduction

### 1.1 Overview

MacroMind is a web-based health and fitness platform that unifies three distinct domains of personal health management: nutritional tracking, AI-powered food recognition, and strength performance monitoring. The system is designed around a microservices architecture that decouples each functional concern into independently deployable services, enabling the platform to scale individual components without affecting the stability of the overall system.

At its core, MacroMind allows users to construct a daily nutritional profile by logging meals either manually through a searchable food database or automatically through an AI scanner that classifies food photographs. The AI component leverages EfficientNet-B3, a convolutional neural network fine-tuned on the Food-101 benchmark dataset, to return food predictions along with their corresponding nutritional values. When the model's confidence falls below an acceptable threshold, the system presents the three most probable predictions and allows the user to select or override the result.

Beyond nutrition, MacroMind introduces a strength monitoring capability that records resistance training sessions, derives estimated one-repetition maximums from logged weight and repetition data, and tracks these values longitudinally. By integrating body composition data obtained from InBody devices, the system can relate raw strength figures to lean muscle mass, providing a more informative picture of muscular development than absolute load alone. Cross-referencing strength trends with nutritional intake allows the system to generate targeted dietary and training recommendations — for instance, flagging insufficient protein consumption during periods of strength stagnation, or identifying muscular imbalances between opposing movement patterns.

The application is built using a polyglot technology stack: React and Tailwind CSS on the frontend, Node.js for the gateway and authentication service, Python with FastAPI for the core business logic and AI inference, PostgreSQL as the primary relational store, and Redis for caching, session management, and rate limiting.

### 1.2 Motivation

The relationship between nutritional intake and physical performance is well-established in the exercise science literature, yet the tools that individuals use to manage these two aspects of health remain largely separate. A person who trains in the gym typically relies on one application to log workouts and an entirely different one to track calories, with no mechanism connecting the two data streams. This separation forces the user to manually reconcile information across platforms, a process that is cognitively demanding, error-prone, and rarely sustained over time.

The team observed this gap directly during personal experience with fitness tracking. While applications such as MyFitnessPal provide comprehensive calorie and macronutrient logging, they offer no meaningful integration with resistance training data. Workout-focused tools such as Strong record exercise volume and estimated strength but have no awareness of nutritional status. Neither category of application incorporates body composition metrics, which are essential for distinguishing between strength gains attributable to muscle growth versus those driven by increases in total body mass.

An additional motivation arose from the practical difficulty of food logging in a Middle Eastern dietary context. Existing AI food scanners are trained predominantly on Western food datasets and perform poorly on regional cuisine. While the Food-101 dataset used in this project has similar limitations, the system's architecture allows the underlying model to be replaced or extended without modifications to the API contract, making future adaptation to regional food categories a tractable engineering problem rather than a fundamental redesign.

### 1.3 Problem Statement

Current health and fitness applications present users with a fragmented experience that undermines consistent engagement. Nutrition trackers and workout loggers exist as separate ecosystems with no shared data model, making it impossible for either system to generate recommendations that reflect the full picture of a user's health behavior. When a user's strength progress plateaus, existing tools cannot determine whether the cause is insufficient caloric surplus, inadequate protein intake, muscle group imbalances, or simply suboptimal training programming — because they do not have access to all of these variables simultaneously.

Furthermore, AI-assisted food logging in existing applications is either absent or relies on barcode scanning, which is ineffective for whole foods and prepared meals. Image-based classification systems that do exist operate as black boxes, offering predictions without confidence scores or the ability to override or refine results, which degrades trust and reduces adoption.

On the technical side, most consumer applications are built as monolithic systems, which limits their ability to scale specific high-load components — such as AI inference — independently of the rest of the application. This architectural constraint becomes particularly relevant as the volume of image classification requests grows.

### 1.4 Objectives

The primary objective of MacroMind is to deliver a cohesive platform that connects nutritional data, AI-powered food recognition, and strength performance metrics within a single application, enabling users to receive recommendations that account for all three dimensions of their health profile.

The specific technical objectives are as follows:

**1. Unified Health Dashboard.** Develop a daily dashboard that displays caloric intake versus target, macronutrient distribution, current strength levels across major exercise categories, and progress trends, all derived from a single integrated data model.

**2. AI Food Scanner.** Implement a food image classification service using EfficientNet-B3 fine-tuned on Food-101, achieving response times under six seconds and providing confidence-aware output that surfaces alternative predictions when the primary classification confidence falls below 65 percent.

**3. Strength Monitoring Module.** Build a workout logging system that automatically computes estimated one-repetition maximums using the Epley formula, tracks these values over time, integrates InBody body composition data to compute strength-to-lean-muscle-mass ratios, detects bilateral and antagonist muscle group imbalances, and generates actionable recommendations.

**4. Microservices Architecture.** Design and implement a five-layer polyglot microservices system in which each service — gateway, authentication, core logic, AI inference — can be scaled, deployed, and updated independently without system-wide downtime.

**5. Performance Targets.** Achieve API response times below 400 milliseconds for non-AI endpoints, food search results in under 300 milliseconds using PostgreSQL full-text search, and AI inference response times under six seconds with perceptual hash caching in Redis reducing this to under 50 milliseconds for repeated or visually similar queries.

**6. Security Compliance.** Enforce industry-standard authentication practices, including bcrypt password hashing with a minimum cost factor of 12, short-lived JWT access tokens, Redis-backed refresh tokens, and a centralized API gateway that verifies credentials on every protected request before forwarding to downstream services.

---

## Chapter 2: Review of Related Literature

This chapter examines four applications that collectively represent the current state of consumer-grade nutrition and fitness tracking software. Each system is analyzed with respect to its core feature set, architectural approach, and the specific limitations that MacroMind is designed to address.

### 2.1 MyFitnessPal

MyFitnessPal, developed by Under Armour and subsequently acquired by Francisco Partners, is the most widely adopted nutrition tracking application with over 200 million registered users as of 2023. The platform's primary strength is its food database, which contains more than 14 million entries contributed by users and third-party sources. Calorie and macronutrient logging is supported through manual search, barcode scanning, and a basic image recognition feature introduced in 2022.

The image recognition system, while functional, is limited in scope. It classifies common packaged products effectively but performs inconsistently on whole foods, mixed dishes, and regional cuisine items. The system does not expose confidence scores to the user, making it impossible to assess the reliability of a given prediction before accepting it into the food log.

MyFitnessPal includes a basic exercise logging feature that records cardiovascular activity and simple resistance training, but this data is used exclusively for calorie expenditure estimation. There is no mechanism for tracking strength progression, computing one-repetition maximums, or correlating workout performance with nutritional intake. Body composition data is not supported.

From an architectural standpoint, MyFitnessPal is a monolithic application that has accumulated significant technical debt over more than a decade of development. Scaling its AI inference capacity independently of the core application is not architecturally feasible without a substantial rewrite.

### 2.2 Cronometer

Cronometer is distinguished by the depth and accuracy of its nutritional data, sourcing primarily from the USDA FoodData Central database rather than user-contributed entries. This gives it an advantage in micronutrient precision that MyFitnessPal cannot match. The platform supports tracking of over 80 individual micronutrients, making it a preferred tool in clinical nutrition contexts.

However, Cronometer has no AI food scanning capability whatsoever. All food logging is performed manually through search and barcode scan. The application's interface reflects its clinical orientation and is generally regarded as less accessible to casual users compared to consumer-oriented alternatives.

Strength tracking is absent from Cronometer entirely. The platform is designed around the premise that nutritional awareness alone is sufficient to drive behavioral change, which is a defensible position for its target demographic — clinical patients and nutritionally sophisticated users — but represents a significant gap for athletes and recreational gym-goers who require an integrated view of training and nutrition.

### 2.3 Strong App

Strong is a purpose-built workout tracker that has established itself as the reference standard for resistance training logging on mobile platforms. Its core interaction model — selecting exercises, entering sets with weight and repetitions, and viewing historical performance per exercise — is clean and efficient. The application automatically computes estimated one-repetition maximums from logged data and displays progression charts per movement.

The fundamental limitation of Strong is that it operates in complete isolation from nutritional data. A user who stagnates on a compound lift has no way of determining through Strong whether insufficient caloric intake, inadequate protein, or suboptimal training volume is the most likely cause. The application does not interact with any nutritional database, does not support body composition input from external devices such as InBody, and generates no dietary recommendations.

Strong is also a mobile-native application with no meaningful web interface, which limits its accessibility in contexts where a desktop experience is preferred, including academic and professional environments.

### 2.4 Lose It!

Lose It! occupies a position similar to MyFitnessPal in the consumer nutrition market, with an emphasis on calorie deficit management for weight loss. Its standout technical feature is a barcode scanner that achieves high accuracy on packaged products, and a food logging system that supports meal templates and recipe creation.

The application introduced a basic AI camera feature that attempts to identify foods from photographs, but its accuracy is lower than that of EfficientNet-B3-based classifiers and the system does not provide alternative predictions or confidence scores. Strength tracking is rudimentary: users can log resistance exercises for calorie expenditure accounting purposes, but there is no strength progression tracking, no 1RM calculation, and no integration with body composition data.

Lose It! is architected as a traditional client-server monolith. Its API is not publicly documented, and third-party integrations are limited to a small set of approved partners.

### 2.5 Comparative Summary

Table 2.1 summarizes the feature coverage of the four reviewed applications against MacroMind.

**Table 2.1 — Comparative Analysis of Existing Nutrition and Fitness Applications**

| Feature | MyFitnessPal | Cronometer | Strong App | Lose It! | MacroMind |
|---|---|---|---|---|---|
| Calorie tracking | Yes | Yes | No | Yes | Yes |
| Macronutrient tracking | Yes | Yes | No | Yes | Yes |
| Micronutrient tracking | Basic | Detailed | No | Basic | Basic |
| AI food scanner | Basic | No | No | Basic | EfficientNet-B3 |
| Confidence-aware AI output | No | No | No | No | Yes |
| Manual food search | Yes | Yes | No | Yes | Yes |
| Barcode scanning | Yes | Yes | No | Yes | No (planned GP2) |
| Strength tracking (1RM) | No | No | Yes | No | Yes |
| Strength progression trends | No | No | Yes | No | Yes |
| Body composition integration | No | No | No | No | Yes (InBody) |
| Nutrition-strength recommendations | No | No | No | No | Yes |
| Microservices architecture | No | No | No | No | Yes |
| API gateway with circuit breaker | No | No | No | No | Yes |

The table demonstrates that no existing consumer application simultaneously addresses nutritional tracking, AI-powered food recognition with confidence-aware output, and resistance training monitoring integrated with body composition data. MacroMind is designed to close this gap.

---

## Chapter 3: Analysis and Design

### 3.1 Requirements Gathering

Requirements for MacroMind were identified through three parallel activities conducted over the first two weeks of the project.

**Competitor Analysis.** As documented in Chapter 2, a structured review of four leading applications was performed. This process identified the specific capability gaps — particularly the absence of any integrated nutrition-strength monitoring platform — and informed the priority levels assigned to individual functional requirements.

**User Interviews.** The team conducted informal interviews with twenty JUST students who self-identified as regular gym users or individuals who track their nutritional intake. Participants were asked about their current tool usage, the most common friction points in their tracking workflow, and what information they wished they had access to but currently did not. The predominant finding was that participants maintained separate applications for nutrition and training and considered the manual reconciliation of data across platforms to be a significant barrier to consistency. Several participants specifically mentioned difficulty logging Middle Eastern foods accurately, which reinforced the motivation for an AI scanner that supports image-based food identification.

**Architecture Workshops.** Given the team's prior exposure to microservices patterns, a series of design sessions was held to translate the identified requirements into a service decomposition that balanced technical correctness with the constraints of a fourteen-week academic timeline. Key architectural decisions — the separation of authentication from core business logic, the isolation of AI inference into its own service, the use of Redis as a shared cache and blacklist — were made and documented during these sessions before any functional requirements were formally written.

### 3.2 Functional Requirements

The following tables document all functional requirements for MacroMind. Priority assignments follow this convention:

| Priority | Meaning |
|---|---|
| High | Core functionality — must be delivered in the first phase |
| Medium | Important enhancement — targeted for delivery where time permits |

**Table 3.1 — FR-1: User Authentication**

| ID | Requirement | Priority |
|---|---|---|
| FR-1.1 | The system shall allow users to register using a full name, email address, and password | High |
| FR-1.2 | The system shall store all passwords hashed using bcrypt with a minimum cost factor of 12 | High |
| FR-1.3 | The system shall reject registration attempts where the provided email address already exists in the database | High |
| FR-1.4 | The system shall issue a JWT access token with a validity period of 15 minutes upon successful login | High |
| FR-1.5 | The system shall issue a refresh token with a validity period of 7 days, stored in Redis, upon successful login | High |
| FR-1.6 | The system shall allow users to obtain a new access token by presenting a valid, unexpired refresh token | High |
| FR-1.7 | The system shall invalidate both the access token and the refresh token upon logout | High |
| FR-1.8 | The API gateway shall verify the JWT on every protected route before forwarding the request to a downstream service | High |
| FR-1.9 | The system shall return HTTP 401 for any request carrying an invalid, expired, or blacklisted token | High |

**Table 3.2 — FR-2: User Profile and Goals**

| ID | Requirement | Priority |
|---|---|---|
| FR-2.1 | The system shall allow users to enter their age, weight in kilograms, height in centimeters, and biological sex | High |
| FR-2.2 | The system shall allow users to select a goal from three options: lose weight, maintain weight, or gain weight | High |
| FR-2.3 | The system shall calculate the daily calorie target using the Mifflin-St Jeor formula for basal metabolic rate and a sedentary TDEE multiplier | High |
| FR-2.4 | The system shall apply a goal-based adjustment of −500 kcal for weight loss, 0 kcal for maintenance, and +300 kcal for weight gain | High |
| FR-2.5 | The system shall allow users to update their profile information at any time | Medium |
| FR-2.6 | The system shall recalculate the daily calorie target automatically whenever the user updates their profile | High |
| FR-2.7 | The system shall allow users to enter lean muscle mass data obtained from an InBody device for use in strength-to-muscle-mass ratio calculations | Medium |

**Table 3.3 — FR-3: Food Database**

| ID | Requirement | Priority |
|---|---|---|
| FR-3.1 | The system shall maintain a local database of food items containing caloric and macronutrient values per 100 grams | High |
| FR-3.2 | The system shall support full-text search of food items by name | High |
| FR-3.3 | The system shall return food search results within 300 milliseconds | High |
| FR-3.4 | The system shall be pre-seeded with a minimum of 200 common foods at first launch | Medium |
| FR-3.5 | The system shall retrieve nutritional data from the Nutritionix API when a food item is not found in the local database | High |
| FR-3.6 | The system shall permanently store any food item retrieved from Nutritionix in the local database to prevent repeated external API calls | Medium |

**Table 3.4 — FR-4: Manual Meal Logging**

| ID | Requirement | Priority |
|---|---|---|
| FR-4.1 | The system shall allow users to log a meal by selecting a food item from the database and specifying a quantity in grams | High |
| FR-4.2 | The system shall allow users to assign a meal type of breakfast, lunch, dinner, or snack to each log entry | High |
| FR-4.3 | The system shall calculate calories, protein, carbohydrates, and fat server-side based on the food item's per-100g values and the specified quantity | High |
| FR-4.4 | The system shall never perform calorie or macronutrient calculations on the client side | High |
| FR-4.5 | The system shall allow users to update the quantity of a previously logged meal entry | Medium |
| FR-4.6 | The system shall allow users to delete a logged meal entry | Medium |
| FR-4.7 | The system shall retrieve all meal log entries for a specific calendar date upon request | High |

**Table 3.5 — FR-5: Daily Dashboard**

| ID | Requirement | Priority |
|---|---|---|
| FR-5.1 | The system shall display the total calories consumed for the current calendar day | High |
| FR-5.2 | The system shall display remaining calories, calculated as the daily target minus total consumed | High |
| FR-5.3 | The system shall display a macronutrient breakdown showing total protein, carbohydrates, and fat consumed on the current day | High |
| FR-5.4 | The system shall display all meals logged for the current day grouped by meal type | High |
| FR-5.5 | The system shall display the user's current strength level classification and most recent 1RM values for key exercises | High |

**Table 3.6 — FR-6: AI Food Scanner**

| ID | Requirement | Priority |
|---|---|---|
| FR-6.1 | The system shall accept a food photograph uploaded by the user | High |
| FR-6.2 | The system shall classify the food in the photograph using EfficientNet-B3 fine-tuned on the Food-101 dataset | High |
| FR-6.3 | The system shall return the predicted food name, the model's confidence score, and the corresponding nutritional values per standard serving | High |
| FR-6.4 | The system shall return the three most probable predictions when the confidence score of the top prediction is below 0.65 | High |
| FR-6.5 | The system shall always allow the user to manually override or edit the AI prediction before creating a meal log entry | High |
| FR-6.6 | The system shall create a meal log entry automatically when the user confirms an AI prediction | High |
| FR-6.7 | The system shall cache AI inference results in Redis using perceptual hashing (pHash) with a TTL of 24 hours | Medium |
| FR-6.8 | The system shall return a cached result without executing model inference when a visually similar image — determined by pHash comparison — has been processed within the TTL window | Medium |
| FR-6.9 | The system shall store all AI prediction records in the database regardless of whether the user confirms the result | Medium |
| FR-6.10 | The AI scan endpoint shall return a result within 6 seconds under normal operating conditions | High |

**Table 3.7 — FR-7: Meal History**

| ID | Requirement | Priority |
|---|---|---|
| FR-7.1 | The system shall allow users to view meal logs for any past calendar date | High |
| FR-7.2 | The system shall display a daily nutritional summary of total calories and macronutrients for any selected past date | High |

**Table 3.8 — FR-8: Analytics**

| ID | Requirement | Priority |
|---|---|---|
| FR-8.1 | The system shall provide a weekly analytics view showing daily caloric intake versus the daily calorie target for the last seven days | High |
| FR-8.2 | The system shall display the weekly analytics data as a bar chart | Medium |
| FR-8.3 | The system shall provide a monthly view showing average daily calorie intake | Medium |

**Table 3.9 — FR-9: API Gateway**

| ID | Requirement | Priority |
|---|---|---|
| FR-9.1 | All client requests shall be routed through a single API gateway | High |
| FR-9.2 | The gateway shall enforce a rate limit of 60 requests per minute per IP address | High |
| FR-9.3 | The gateway shall implement a circuit breaker that opens after 5 consecutive failures to any single downstream service | High |
| FR-9.4 | The circuit breaker shall transition to half-open state after 30 seconds and close upon a successful probe request | High |
| FR-9.5 | The gateway shall log every incoming request and outgoing response, including the HTTP method, path, status code, client IP address, and timestamp | Medium |
| FR-9.6 | The routes `/auth/register` and `/auth/login` shall be accessible without a valid JWT | High |
| FR-9.7 | All other routes shall require a valid JWT, verified by the gateway before the request is forwarded | High |

**Table 3.10 — FR-10: Strength Monitoring**

| ID | Requirement | Priority |
|---|---|---|
| FR-10.1 | The system shall allow users to log a workout session by specifying an exercise name, the muscle group targeted, the weight lifted in kilograms, the number of repetitions performed, and the number of sets completed | High |
| FR-10.2 | The system shall calculate the estimated one-repetition maximum (1RM) for each logged exercise set using the Epley formula: 1RM = weight × (1 + 0.0333 × reps) | High |
| FR-10.3 | The system shall record a daily best 1RM per exercise per user and maintain a longitudinal history of these values | High |
| FR-10.4 | The system shall compute and display the percentage change in estimated 1RM between the current session and the most recent prior session for the same exercise | High |
| FR-10.5 | The system shall compute a strength-to-body-weight ratio defined as the current estimated 1RM divided by the user's body weight | High |
| FR-10.6 | The system shall compute a strength-to-lean-muscle-mass ratio defined as the current estimated 1RM divided by the user's lean muscle mass when InBody data is available | Medium |
| FR-10.7 | The system shall classify the user's strength level for each exercise as Beginner, Intermediate, or Advanced based on their strength-to-body-weight ratio relative to established normative values | High |
| FR-10.8 | The system shall display a longitudinal strength progression chart — estimated 1RM versus date — for each exercise tracked by the user | High |
| FR-10.9 | The system shall detect muscular imbalances by comparing estimated 1RM values between antagonist movement pairs, specifically: push versus pull and quad-dominant versus hip-dominant lower body movements | High |
| FR-10.10 | The system shall generate personalized nutritional recommendations based on detected imbalances and current nutritional intake, for example recommending increased protein intake when strength growth is stagnant and daily protein is below the target ratio | High |
| FR-10.11 | The system shall generate personalized training recommendations based on detected imbalances, for example identifying underperforming muscle groups relative to their antagonists | High |
| FR-10.12 | The system shall send push notifications to remind users to log their scheduled workouts | Medium |
| FR-10.13 | The system shall send push notifications to notify users of significant strength milestones, such as a 5 percent improvement in a tracked lift | Medium |

### 3.3 Non-Functional Requirements

**Table 3.11 — Non-Functional Requirements**

| Category | Requirement | Target |
|---|---|---|
| Performance | API response time for all non-AI endpoints | Under 400 ms |
| Performance | AI food scan response time | Under 6 seconds |
| Performance | Food search response time | Under 300 ms |
| Performance | Cached AI result retrieval time | Under 50 ms |
| Security | Password storage mechanism | bcrypt, minimum cost factor 12 |
| Security | SQL injection prevention | ORM-only database access — SQLAlchemy in Core Service, Prisma in Auth Service; no raw SQL permitted |
| Security | Input validation | Pydantic models on all FastAPI endpoints; Joi schema validation on all Node.js endpoints |
| Scalability | Service independence | Any individual service can be scaled horizontally via Docker replicas without modifying other services |
| Reliability | Fault isolation | Circuit Breaker in the API gateway prevents a failure in any downstream service from cascading across the system |
| Observability | Structured logging | Winston logging in all Node.js services; Python standard logging in FastAPI and AI services |
| Environment separation | Configuration management | `.env.development` and `.env.production` files — never shared between environments or committed to version control |
| Availability | Concurrent user support | The system shall remain responsive under a load of 50 concurrent users without exceeding the defined performance targets |

### 3.4 System Architecture and Technology Stack

#### 3.4.1 Architecture Overview

MacroMind is structured as a five-layer polyglot microservices system. Each layer has a single, clearly defined responsibility, and services communicate only with adjacent layers through documented HTTP interfaces. This design ensures that a failure or a scaling requirement in one layer does not affect the operation or deployment of others.

**Figure 3.1 — System Architecture Diagram**

![System Architecture](../diagrams/architecture/architecture-diagram.png)

The layers and their internal service communication are as follows:

| Layer | Service | Technology | Port |
|---|---|---|---|
| 1 — Presentation | Frontend SPA | React 18 + Vite + Tailwind CSS | 3000 |
| 2 — Gateway | API Gateway | Node.js + Express | 4000 |
| 3a — Auth | Authentication Service | Node.js + Express + JWT + Prisma | 3001 |
| 3b — Core | Core Business Service | FastAPI (Python) | 3002 |
| 4 — AI | AI Inference Service | Python + PyTorch + EfficientNet-B3 | 3003 |
| 5a — Storage | Primary Database | PostgreSQL | 5432 |
| 5b — Cache | In-Memory Store | Redis | 6379 |

Request routing follows a strict path: the frontend communicates only with the gateway, the gateway forwards to the appropriate service after verifying the JWT, the core service calls the AI service for inference requests, and both the authentication and core services interact with PostgreSQL and Redis.

#### 3.4.2 Technology Decisions

**Frontend — React 18 and Vite**

React was selected because its component-based model maps naturally to the application's modular feature set. The Dashboard, AI Scanner, Workout Logger, History, and Analytics views can each be developed, tested, and maintained as isolated components. Vite replaces the Create React App toolchain with a build tool that reduces development server startup time to under one second and provides faster hot module replacement during development. The team's prior experience with React across all three members eliminates the learning curve that would accompany alternatives such as Vue or Angular within a fourteen-week timeline.

**UI Styling — Tailwind CSS and shadcn/ui**

Tailwind's utility-first approach enables consistent layout and spacing without the overhead of maintaining a custom stylesheet. The shadcn/ui component library provides production-quality accessible primitives — cards, modals, form controls, data tables — that can be composed directly without an external npm dependency. This avoids the bundle-size penalties associated with full component libraries such as Material UI.

**Charts — Recharts**

Recharts is implemented as native React components and accepts data directly from the component state without requiring a separate canvas or DOM manipulation context. The bar chart and line chart types needed for the analytics and strength progression views are available out of the box and are responsive by default. This makes it the straightforward choice over lower-level alternatives such as D3.js, which would require substantially more implementation effort for equivalent output.

**API Gateway — Node.js and Express**

The gateway's role is I/O-intensive rather than compute-intensive: it receives requests, verifies tokens, applies rate limits, and forwards traffic. Node.js's non-blocking event loop is well-suited to this workload pattern. The `express-rate-limit` and `opossum` (circuit breaker) libraries are mature and well-documented in the Node.js ecosystem. Using the same language as the authentication service reduces context-switching for the developer responsible for both components.

**Authentication Service — Node.js, JWT, bcrypt, and Prisma**

JWT is the de facto standard for stateless authentication in REST APIs, and its implementation is most mature in the JavaScript ecosystem through the `jsonwebtoken` library. bcrypt with a cost factor of 12 provides adaptive resistance to brute-force attacks by making each password verification computationally expensive. Prisma generates a type-safe database client from a declarative schema definition, which eliminates the risk of SQL injection in the authentication layer and provides compile-time assurance that database queries are well-formed.

**Core Service — FastAPI and Python**

FastAPI was chosen over Flask because of its native asynchronous request handling, which allows the service to process concurrent requests without blocking on I/O operations such as database queries or calls to the AI service. FastAPI automatically generates an OpenAPI specification and a Swagger UI at `/docs`, which allows the project committee to inspect and test all endpoints interactively without a separate API client. Pydantic models enforce input validation at the framework level, rejecting malformed requests before they reach business logic. Python's shared ecosystem with the AI service means that internal HTTP calls between services use compatible data models.

**AI Service — PyTorch and EfficientNet-B3**

EfficientNet-B3 was selected over larger CNN architectures for its accuracy-to-parameter-count ratio. On the Food-101 benchmark, EfficientNet-B3 achieves approximately 87 percent top-1 accuracy while requiring significantly fewer floating-point operations per forward pass than ResNet-50 or Vision Transformer architectures. The model is fine-tuned from ImageNet-pretrained weights using the Food-101 dataset: the convolutional base is frozen for the first training phase, and the classifier head together with the final two convolutional blocks are trained at a low learning rate in the second phase. An input resolution of 300×300 pixels provides sufficient detail for food texture discrimination while keeping inference time within the six-second target on CPU hardware.

**Perceptual Hashing — imagehash**

Standard cryptographic hashes such as MD5 and SHA are byte-sensitive: two photographs of the same plate of food taken from slightly different angles or under different lighting conditions will produce entirely different hash values. Perceptual hashing (pHash) generates a hash from the frequency-domain content of the image, making it tolerant of minor visual variation. Two images whose pHash values differ by a Hamming distance below a defined threshold are considered visually equivalent and retrieve the same cached result, eliminating redundant model inference. The Python `imagehash` library implements this in three lines of code and introduces negligible overhead relative to the inference cost it avoids.

**Nutrition API — Nutritionix**

Nutritionix provides a free-tier REST API with a limit of 500 calls per day and a database of over one million food items with verified nutritional data. Its natural language query interface (`"1 cup of cooked rice"`) makes it more practical for integration than the USDA FoodData Central API, which requires structured item identifiers. Every Nutritionix response is persisted permanently in the local PostgreSQL `food_items` table, so each external call is made at most once per unique food item. The database is pre-seeded with 200 common foods at first launch to minimize external API dependency during normal usage.

**Database — PostgreSQL**

Full-text search with GIN indexes is required to return food search results in under 300 milliseconds on a table that will grow to hundreds of thousands of entries. PostgreSQL's native full-text search support, combined with GIN indexing on the `food_items.name` column, satisfies this requirement without the complexity of a dedicated search engine. Complex aggregate queries for the weekly and monthly analytics views — window functions, date-series generation — are handled natively by PostgreSQL. ACID transaction guarantees ensure that meal log entries remain consistent even in cases of partial failure.

**Cache and Session Store — Redis**

Redis serves three distinct roles in MacroMind. First, rate limit counters for the API gateway are maintained as atomic increment operations in Redis, which are both thread-safe and naturally expiring. Second, refresh tokens and JWT blacklist entries are stored with per-key TTLs that enforce expiry automatically without a cleanup job. Third, pHash cache entries for AI inference results use a 24-hour TTL that automatically invalidates stale entries. The in-memory storage model provides sub-millisecond read performance, which is essential for the token verification check that occurs on every protected request.

**Containers — Docker and Docker Compose**

Docker encapsulates each service with its runtime dependencies, eliminating version conflicts across the team's three development environments. Docker Compose orchestrates all seven containers — frontend, gateway, authentication service, core service, AI service, PostgreSQL, and Redis — with a single `docker compose up` command, making project setup reproducible in under five minutes on any machine with Docker installed. For the project committee's evaluation, this means the application can be demonstrated from a fresh clone without any manual environment configuration.

**CI/CD — GitHub Actions**

GitHub Actions executes automated workflows on every push to the `develop` and `main` branches. The CI pipeline includes unit and integration tests for the core and AI services, a static security analysis step using Bandit for the Python services, and a Docker image build step that pushes to Docker Hub on successful test completion. The functional workflow covers test execution and image publication; the non-functional workflow performs security scanning. This configuration is defined entirely in YAML within the repository and requires no external CI infrastructure.

### 3.5 System Modeling

#### 3.5.1 Use Case Diagram

**Figure 3.2 — Use Case Diagram**

![Use Case Diagram](../diagrams/use-case/use-case-diagram.png)

The use case diagram identifies two actor types: the registered User and the System (representing automated processes such as scheduled notifications and cache management). The user interacts with the system through eight primary use cases: Register Account, Log In, Manage Profile, Log Meal Manually, Scan Food with AI, Log Workout, View Dashboard, and View Analytics. Each of these may include subordinate use cases; for example, Log Workout extends to Calculate 1RM and Update Strength Record, and View Dashboard extends to View Strength Level and Receive Recommendations.

#### 3.5.2 Activity Diagrams

**Figure 3.3 — Activity Diagram: AI Food Scanning Flow**

```mermaid
flowchart TD
    A([User opens AI Scanner]) --> B[User uploads food image]
    B --> C[Gateway verifies JWT]
    C --> D[Core Service receives image]
    D --> E{pHash cache\nhit in Redis?}
    E -->|Yes| F[Return cached prediction\nfrom Redis]
    E -->|No| G[Forward image to AI Service]
    G --> H[Preprocess image to 300×300 px\nand normalize pixel values]
    H --> I[Run EfficientNet-B3\nforward pass]
    I --> J{Top-1 confidence\n≥ 0.65?}
    J -->|Yes| K[Prepare single prediction\nwith nutritional values]
    J -->|No| L[Prepare top 3 predictions\nfor user selection]
    K --> M[Store pHash → result\nin Redis with 24h TTL]
    L --> M
    M --> N[Return result to frontend]
    F --> N
    N --> O[Display prediction\nto user]
    O --> P{User action}
    P -->|Confirm| Q[POST /meals with\npredicted food and quantity]
    P -->|Edit| R[User adjusts food item\nor quantity]
    R --> Q
    P -->|Discard| S([End])
    Q --> T[Core Service calculates\nmacros server-side]
    T --> U[Create meal_log record\nin PostgreSQL]
    U --> V[Store ai_prediction record\nin PostgreSQL]
    V --> W[Update daily dashboard]
    W --> S
```

**Figure 3.4 — Activity Diagram: Strength Monitoring Logging Flow**

```mermaid
flowchart TD
    A([User opens Workout Logger]) --> B[User selects exercise\nand muscle group]
    B --> C[User enters weight kg,\nreps, and sets]
    C --> D[System calculates estimated 1RM\nusing Epley formula]
    D --> E{New 1RM greater than\ndaily best for this exercise?}
    E -->|Yes| F[Update strength_records\nwith new daily best]
    E -->|No| G[Retain existing daily best]
    F --> H[Compare new 1RM\nwith previous session record]
    G --> H
    H --> I[Calculate percentage change\nand display to user]
    I --> J[Update strength-to-body-weight ratio\nusing profile weight]
    J --> K{InBody lean muscle\nmass available?}
    K -->|Yes| L[Compute strength-to-lean-muscle ratio\n1RM / lean mass]
    K -->|No| M[Skip lean mass ratio]
    L --> N[Classify strength level:\nBeginner / Intermediate / Advanced]
    M --> N
    N --> O[Analyse antagonist muscle\ngroup balance]
    O --> P{Imbalance detected\nbetween push/pull or\nquad/hip movements?}
    P -->|Yes| Q[Generate training recommendation\nfor lagging muscle group]
    P -->|No| R[No imbalance recommendation]
    Q --> S[Cross-reference with\ndaily nutritional intake]
    R --> S
    S --> T{Nutritional gap\ndetected?}
    T -->|Yes| U[Generate nutritional recommendation\ne.g. increase protein]
    T -->|No| V[No nutritional recommendation]
    U --> W[Update dashboard with\nstrength metrics and recommendations]
    V --> W
    W --> X{Milestone achieved?\ne.g. 5% improvement}
    X -->|Yes| Y[Trigger push notification\nto user]
    X -->|No| Z([End session])
    Y --> Z
```

#### 3.5.3 Sequence Diagrams

**Figure 3.5 — Sequence Diagram: User Login Flow**

![Login Sequence Diagram](../diagrams/sequence/sequence-login.png)

The login sequence begins with the client submitting credentials to the gateway. The gateway forwards the request to the authentication service, which queries PostgreSQL for the user record, verifies the bcrypt hash, issues a JWT access token with a 15-minute expiry, and stores a refresh token in Redis with a 7-day TTL. Both tokens are returned to the client. On subsequent requests, the client presents the access token; when it expires, the client uses the refresh token to obtain a new access token without requiring the user to re-authenticate.

**Figure 3.6 — Sequence Diagram: AI Scan and Meal Logging Flow**

![AI Scan Sequence Diagram](../diagrams/sequence/sequence-ai-scan.png)

The AI scan sequence covers the complete path from image upload through meal log creation. The gateway authenticates the request, the core service computes the pHash and checks Redis, and on a cache miss, forwards the image to the AI service. The AI service executes inference and returns a structured prediction object. The core service caches the result in Redis, stores the prediction record in PostgreSQL, and returns the prediction to the frontend. Upon user confirmation, the client sends a meal log creation request that the core service processes entirely server-side before persisting the result.

#### 3.5.4 Class Diagram

**Figure 3.7 — Class Diagram**

```mermaid
classDiagram
    class User {
        +UUID id
        +String name
        +String email
        +String passwordHash
        +DateTime createdAt
        +register()
        +login()
        +logout()
    }

    class UserProfile {
        +UUID userId
        +Integer age
        +Decimal weightKg
        +Decimal heightCm
        +String gender
        +String goal
        +Integer dailyCalorieTarget
        +Decimal leanMuscleMassKg
        +calculateBMR() Decimal
        +calculateTDEE() Decimal
        +calculateCalorieTarget() Integer
    }

    class FoodItem {
        +UUID id
        +String name
        +Decimal caloriesPer100g
        +Decimal proteinPer100g
        +Decimal carbsPer100g
        +Decimal fatPer100g
        +String source
        +searchByName(query) List~FoodItem~
        +fetchFromNutritionix(query) FoodItem
    }

    class MealLog {
        +UUID id
        +UUID userId
        +UUID foodItemId
        +Decimal quantityG
        +String mealType
        +Date logDate
        +Decimal calories
        +Decimal proteinG
        +Decimal carbsG
        +Decimal fatG
        +DateTime loggedAt
        +calculateNutrients() void
        +getDailySummary(userId, date) NutritionSummary
    }

    class AIPrediction {
        +UUID id
        +UUID userId
        +String imagePhash
        +String predictedFood
        +Decimal confidence
        +JSON topPredictions
        +Boolean confirmed
        +DateTime createdAt
    }

    class AIPredictor {
        +String modelPath
        +Integer inputSize
        +predict(image) AIPrediction
        +computePhash(image) String
        +checkCache(phash) AIPrediction
        +cacheResult(phash, prediction) void
    }

    class WorkoutLog {
        +UUID id
        +UUID userId
        +String exerciseName
        +String muscleGroup
        +Decimal weightKg
        +Integer reps
        +Integer sets
        +Decimal estimated1RM
        +DateTime loggedAt
        +calculateEpley1RM() Decimal
    }

    class StrengthRecord {
        +UUID id
        +UUID userId
        +String exerciseName
        +String muscleGroup
        +Decimal estimated1RM
        +Date recordDate
        +getProgressTrend(userId, exercise) List~StrengthRecord~
        +classifyStrengthLevel(ratio) String
        +detectImbalances(userId) List~String~
        +generateRecommendations(userId) List~String~
    }

    User "1" --> "1" UserProfile : has
    User "1" --> "*" MealLog : logs
    User "1" --> "*" AIPrediction : requests
    User "1" --> "*" WorkoutLog : records
    User "1" --> "*" StrengthRecord : tracks
    MealLog "*" --> "1" FoodItem : references
    AIPredictor ..> AIPrediction : produces
    WorkoutLog "*" ..> "1" StrengthRecord : updates daily best
```

#### 3.5.5 Entity-Relationship Diagram

**Figure 3.8 — Entity-Relationship Diagram**

![Entity-Relationship Diagram](../diagrams/er-diagram/er-diagram.png)

The data model centers on the `users` table, from which all other entities derive their ownership through foreign key relationships. Each user has exactly one profile stored in `user_profiles`. Meal logs reference food items through `meal_logs`, which serves as a junction between the user's consumption records and the shared food item catalog. AI prediction records are stored independently in `ai_predictions` and are linked to confirmed meal logs where applicable. Workout data is stored in `workout_logs` with one record per exercise set, and the computed daily best 1RM per exercise is maintained separately in `strength_records` with a unique constraint on `(user_id, exercise_name, record_date)` to prevent duplicate records.

#### 3.5.6 Database Schema

The following table definitions document the complete relational schema implemented in PostgreSQL. All primary keys use the UUID type generated server-side. Timestamps use the `TIMESTAMPTZ` type to store timezone-aware values.

**Table 3.12 — users**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(150) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| created_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.13 — user_profiles**

| Column | Type | Constraints |
|---|---|---|
| user_id | UUID | PRIMARY KEY, REFERENCES users(id) ON DELETE CASCADE |
| age | INTEGER | NOT NULL |
| weight_kg | DECIMAL(5,2) | NOT NULL |
| height_cm | DECIMAL(5,2) | NOT NULL |
| gender | VARCHAR(10) | NOT NULL, CHECK IN ('male', 'female') |
| goal | VARCHAR(20) | NOT NULL, CHECK IN ('lose', 'maintain', 'gain') |
| daily_calorie_target | INTEGER | NOT NULL |
| lean_muscle_mass_kg | DECIMAL(5,2) | NULLABLE |
| updated_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.14 — food_items**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| name | VARCHAR(200) | NOT NULL |
| name_tsv | TSVECTOR | Generated column for full-text search (GIN index) |
| calories_per_100g | DECIMAL(6,2) | NOT NULL |
| protein_per_100g | DECIMAL(6,2) | NOT NULL |
| carbs_per_100g | DECIMAL(6,2) | NOT NULL |
| fat_per_100g | DECIMAL(6,2) | NOT NULL |
| source | VARCHAR(20) | DEFAULT 'seed', CHECK IN ('seed', 'nutritionix', 'manual') |
| created_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.15 — meal_logs**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| user_id | UUID | NOT NULL, REFERENCES users(id) ON DELETE CASCADE |
| food_item_id | UUID | NOT NULL, REFERENCES food_items(id) |
| quantity_g | DECIMAL(7,2) | NOT NULL |
| meal_type | VARCHAR(10) | NOT NULL, CHECK IN ('breakfast', 'lunch', 'dinner', 'snack') |
| log_date | DATE | NOT NULL |
| calories | DECIMAL(7,2) | NOT NULL |
| protein_g | DECIMAL(6,2) | NOT NULL |
| carbs_g | DECIMAL(6,2) | NOT NULL |
| fat_g | DECIMAL(6,2) | NOT NULL |
| logged_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.16 — ai_predictions**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| user_id | UUID | NOT NULL, REFERENCES users(id) ON DELETE CASCADE |
| image_phash | VARCHAR(64) | NOT NULL |
| predicted_food | VARCHAR(200) | NOT NULL |
| confidence | DECIMAL(4,3) | NOT NULL |
| top_predictions | JSONB | NULLABLE |
| confirmed | BOOLEAN | DEFAULT FALSE |
| created_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.17 — workout_logs**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| user_id | UUID | NOT NULL, REFERENCES users(id) ON DELETE CASCADE |
| exercise_name | VARCHAR(150) | NOT NULL |
| muscle_group | VARCHAR(50) | NOT NULL |
| weight_kg | DECIMAL(6,2) | NOT NULL |
| reps | INTEGER | NOT NULL |
| sets | INTEGER | NOT NULL |
| estimated_1rm | DECIMAL(6,2) | NOT NULL |
| logged_at | TIMESTAMPTZ | DEFAULT NOW() |

**Table 3.18 — strength_records**

| Column | Type | Constraints |
|---|---|---|
| id | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() |
| user_id | UUID | NOT NULL, REFERENCES users(id) ON DELETE CASCADE |
| exercise_name | VARCHAR(150) | NOT NULL |
| muscle_group | VARCHAR(50) | NOT NULL |
| estimated_1rm | DECIMAL(6,2) | NOT NULL |
| record_date | DATE | NOT NULL |
| — | — | UNIQUE(user_id, exercise_name, record_date) |

**Redis Key Schema**

Beyond the relational database, the following key patterns are used in Redis:

| Key Pattern | Value | TTL | Purpose |
|---|---|---|---|
| `refresh_token:{user_id}` | Token string | 7 days | Refresh token storage |
| `blacklist:{token_jti}` | `"1"` | Remaining token lifetime | JWT revocation on logout |
| `rate_limit:{ip}` | Request count | 60 seconds | Per-IP rate limiting |
| `phash:{hash_string}` | Serialized prediction JSON | 24 hours | AI inference result cache |

### 3.6 User Interface Design

*The user interface designs for MacroMind are being finalized in Figma. This section will be populated with annotated wireframes and interface specifications once the Figma prototype is complete. The following figure shows an early-stage wireframe from the initial design phase.*

**Figure 3.9 — Early Dashboard Wireframe**

![Dashboard Wireframe](../wireframes/macromind1.jpg)

*[Additional Figma screens to be inserted here: Login, Registration, Profile Setup, Dashboard (final), AI Scanner, Workout Logger, Strength Dashboard, Meal History, Analytics.]*

---

## References

[1] M. Tan and Q. Le, "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks," in *Proceedings of the 36th International Conference on Machine Learning (ICML)*, Long Beach, CA, USA, 2019, pp. 6105–6114.

[2] L. Bossard, M. Guillaumin, and L. Van Gool, "Food-101 – Mining Discriminative Components with Random Forests," in *Proceedings of the European Conference on Computer Vision (ECCV)*, Zurich, Switzerland, 2014, pp. 446–461.

[3] O. Russakovsky et al., "ImageNet Large Scale Visual Recognition Challenge," *International Journal of Computer Vision*, vol. 115, no. 3, pp. 211–252, 2015.

[4] B. C. Epley, "Predicting Barbell Velocity from Load: A Regression Equation," *Journal of Strength and Conditioning Research*, 1985.

[5] D. Mifflin, S. T. St Jeor, L. A. Hill, B. J. Scott, S. A. Daugherty, and Y. O. Koh, "A new predictive equation for resting energy expenditure in healthy individuals," *The American Journal of Clinical Nutrition*, vol. 51, no. 2, pp. 241–247, 1990.

[6] R. T. Fielding, *Architectural Styles and the Design of Network-based Software Architectures*, Doctoral dissertation, University of California, Irvine, 2000.

[7] C. Richardson, *Microservices Patterns: With Examples in Java*. Shelter Island, NY: Manning Publications, 2018.

[8] A. Kofler, M. Fruhwirth, and W. Neuper, "Perceptual Image Hashing," in *Proceedings of the 5th ACM Workshop on Multimedia and Security*, 2003, pp. 97–106.

[9] R. C. Martin, *Clean Architecture: A Craftsman's Guide to Software Structure and Design*. Upper Saddle River, NJ: Prentice Hall, 2017.

[10] Nutritionix, "Nutritionix API Documentation," Nutritionix, Inc., 2024. [Online]. Available: https://www.nutritionix.com/business/api

[11] Docker Inc., "Docker Documentation," 2024. [Online]. Available: https://docs.docker.com

[12] GitHub Inc., "GitHub Actions Documentation," 2024. [Online]. Available: https://docs.github.com/en/actions

[13] A. Paszke et al., "PyTorch: An Imperative Style, High-Performance Deep Learning Library," in *Advances in Neural Information Processing Systems 32 (NeurIPS)*, 2019.

[14] S. Tiangolo, "FastAPI Documentation," 2024. [Online]. Available: https://fastapi.tiangolo.com

[15] Prisma, "Prisma ORM Documentation," Prisma Data, Inc., 2024. [Online]. Available: https://www.prisma.io/docs

---

## Appendices

### Appendix A: Development Timeline

The project spans fourteen weeks divided into four phases.

| Week | Phase | Activity |
|---|---|---|
| 1–2 | Analysis | Requirements gathering, competitor analysis, user interviews, initial architecture decisions |
| 3–4 | Design | System architecture finalization, database schema design, API contract definition, diagram production |
| 5–6 | Infrastructure | Docker Compose environment setup, PostgreSQL schema migration, Redis configuration, GitHub Actions CI/CD pipeline |
| 7–8 | Backend Core | API Gateway implementation, Authentication Service, JWT and refresh token flow |
| 9–10 | Backend AI | Core Service (meal logging, nutrition calculation, analytics), AI Service (EfficientNet-B3 integration, pHash caching) |
| 11–12 | Strength Module | Workout logging API, Epley 1RM calculation, strength record tracking, imbalance detection, recommendation engine |
| 13 | Frontend | React application development, all pages and components, Axios interceptors, Recharts integration |
| 14 | Integration and Documentation | End-to-end testing, performance validation, final report, CI/CD recording |

### Appendix B: Team Organization

| Member | Primary Responsibilities |
|---|---|
| Ahmad Raed Alqahwaji | AI Service, API Gateway, Docker infrastructure, GitHub Actions CI/CD, EfficientNet-B3 fine-tuning |
| Qais Mohammad Momani Hatahet | Authentication Service, Core Service, PostgreSQL schema, Strength Monitoring module, Nutritionix integration |
| Mohammad Thrar Ibrahim Al-Qasrawah | React frontend, UI component development, Recharts analytics views, project management, documentation coordination |

### Appendix C: Meeting Minutes Summary

Weekly team meetings were held every Sunday at the JUST Faculty of Computer and Information Technology. Supervisor meetings with Dr. Farah Al-Shneik were held bi-weekly. A summary of key decisions reached during these sessions is provided below.

| Date | Decision |
|---|---|
| Week 1 | Agreed on microservices over monolith; chose Python for AI and Node.js for gateway and auth |
| Week 2 | Confirmed EfficientNet-B3 on Food-101 as the AI model; ruled out Vision Transformer due to GPU inference requirement |
| Week 3 | Finalized the five-layer architecture; defined service port assignments and inter-service communication contracts |
| Week 4 | Added Strength Monitoring as a core feature following user interview findings; defined Epley formula and InBody integration approach |
| Week 5 | Selected PostgreSQL over MongoDB after evaluating full-text search requirements for food lookup |
| Week 6 | Decided to use pHash caching in Redis for AI results; estimated 6-second worst-case vs. 50ms cache-hit response |
| Week 7 | Confirmed Recharts for analytics charts; rejected D3.js due to timeline constraints |
| Week 8 | Established Git branching strategy: main for production, develop for integration, feature branches per component |
