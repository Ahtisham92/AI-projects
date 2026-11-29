# AI Projects Portfolio

> Serverless AI applications built on AWS — real-world implementations using Amazon Bedrock and Claude.

---

## About Me

QA Engineer transitioning into AI Engineering.
Building production-grade AI applications on AWS to develop hands-on expertise in cloud-native AI development.

**Skills I'm building:** AWS Lambda · Amazon Bedrock · Claude AI · API Gateway · S3 · DynamoDB · Python · Serverless Architecture

---

## AWS Bedrock Projects

| # | Project | Description | AWS Services | Status |
|---|---------|-------------|--------------|--------|
| 1 | [AI Code Generator](./aws-bedrock-projects/code-generation/) | REST API that generates code in any language from plain-English instructions | Lambda, Bedrock, API Gateway, S3 | ✅ Live |
| 2 | AI Resume Screener | Scores resumes against job descriptions — returns match %, strengths, gaps, hire recommendation | Lambda, Bedrock, Textract, DynamoDB | 🔄 In Progress |
| 3 | Document Processor | Extracts structured data from invoices and contracts automatically | Lambda, Bedrock Vision, S3, SES | 📋 Planned |
| 4 | Automated Code Reviewer | Reviews code for bugs, security issues and performance problems | Lambda, Bedrock, DynamoDB | 📋 Planned |
| 5 | RAG Application | Chat with your own documents using AI | Bedrock Knowledge Base, OpenSearch, Lambda | 📋 Planned |

---

## Tech Stack

**Cloud Platform:** AWS  
**AI / LLM:** Amazon Bedrock — Claude (Anthropic)  
**Language:** Python 3.11  
**Architecture:** Serverless, Event-driven, REST APIs  

**Services used across projects:**

| Category | Services |
|----------|---------|
| Compute | AWS Lambda |
| API | Amazon API Gateway |
| AI | Amazon Bedrock (Claude Opus 4.6, Claude Sonnet 4.6) |
| Storage | Amazon S3 |
| Database | Amazon DynamoDB |
| Document AI | Amazon Textract |
| Email | Amazon SES |
| Monitoring | Amazon CloudWatch |
| Security | AWS IAM |

---

## Project Architecture (Common Pattern)

```
Client Request
      ↓
API Gateway  ←── REST endpoint
      ↓
AWS Lambda   ←── Business logic + validation
      ↓
Amazon Bedrock (Claude)  ←── AI processing
      ↓
S3 / DynamoDB  ←── Storage
```

---

## Repository Structure

```
ai-projects/
├── README.md                        ← You are here
└── aws-bedrock-projects/
    ├── code-generation/             ✅ Complete
    ├── resume-screener/             🔄 Coming soon
    ├── document-processor/          📋 Planned
    ├── code-reviewer/               📋 Planned
    └── rag-application/             📋 Planned
```

---

## Connect With Me

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=flat&logo=linkedin)](https://linkedin.com/in/YOUR_PROFILE)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=flat&logo=github)](https://github.com/YOUR_USERNAME)

---

*Building in public — follow along as each project gets added.*
