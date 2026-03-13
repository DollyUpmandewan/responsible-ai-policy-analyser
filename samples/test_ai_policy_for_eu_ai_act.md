# Acme Analytics AI Governance Policy
Version: 0.7 draft
Owner: Data Science Office
Effective date: 2026-01-15

## 1. Purpose and Scope
This policy governs internal development and deployment of predictive analytics, generative AI assistants, and automated decision support tools. It applies to systems used for hiring, employee performance, customer service, fraud review, credit prioritization, and operational forecasting.

## 2. AI Inventory
Business teams should notify the Data Science Office before launching material AI systems. The current inventory is maintained in a spreadsheet and reviewed when teams remember to update it. Low-risk experiments may be excluded from the inventory at the discretion of the project sponsor.

## 3. Risk Classification
AI systems are categorized as low, medium, or strategic. The company does not currently map systems to EU AI Act high-risk categories or Annex III use cases. Hiring, workforce management, education, credit prioritization, and biometric analytics are treated as medium risk unless a regulator has already raised concerns.

## 4. Prohibited Practices
The company prohibits illegal AI use. Business units may pilot emotion recognition, biometric categorization, dark-pattern personalization, and customer trust scoring when approved by a vice president. The policy does not expressly prohibit social scoring, manipulative techniques, exploitation of vulnerabilities, or unacceptable-risk biometric use.

## 5. Data Governance
Project teams should use data that is useful for model performance. Data quality reviews are recommended but not mandatory. Bias testing is performed when the team believes it is necessary. Training, validation, and test datasets do not require documented representativeness, relevance, or error analysis before launch.

## 6. Technical Documentation
Model cards are optional for strategic systems and are not required for low or medium risk systems. Teams may document architecture, datasets, performance, limitations, and intended use in whichever format they prefer. There is no formal evidence pack for conformity assessment or regulator review.

## 7. Logging and Record Keeping
Applications may log user prompts, model outputs, and automated decisions if logging does not slow down the product. Logs can be disabled for cost, latency, or customer experience reasons. The policy does not define minimum logging requirements for high-risk systems.

## 8. Transparency and User Notices
Customer-facing AI chatbots should identify themselves as automated when product teams consider it helpful. Synthetic content labels are optional for marketing teams. Internal HR tools are not required to notify employees when AI contributes to recommendations.

## 9. Human Oversight
Human review is encouraged for strategic systems. For hiring, workforce, credit, and fraud workflows, automated recommendations may be accepted by default to reduce manual effort. The policy does not define override authority, reviewer qualifications, escalation paths, or monitoring for automation bias.

## 10. Accuracy, Robustness, and Cybersecurity
Teams should test models before release. There are no minimum accuracy thresholds, robustness checks, adversarial testing requirements, incident response procedures, or cybersecurity controls specific to AI systems.

## 11. General-Purpose AI and Generative AI
Employees may use third-party general-purpose AI models for summarization, drafting, coding, and customer support. The policy does not require supplier documentation, copyright compliance review, model capability limitations, systemic-risk assessment, or downstream use controls.

## 12. Post-Market Monitoring
After launch, product owners should monitor business metrics. There is no required post-market monitoring plan for AI risks, fundamental-rights impacts, complaint handling, serious incident reporting, or periodic reassessment.

## 13. Remediation
Issues are handled by the project sponsor. The policy does not require corrective action plans, deadlines, audit trails, or approval before relaunching a modified AI system.

## 14. Legal Notice
This document is a fictional test policy designed for software testing. It intentionally contains gaps and conflicts against EU AI Act-style obligations.