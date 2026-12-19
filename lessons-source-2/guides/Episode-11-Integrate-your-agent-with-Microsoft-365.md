# AI-103 Episode 11: Integrate Your Agent with Microsoft 365

> **Measurable Learning Objective:** By the end of this guide, you will be able to publish a Microsoft Foundry agent directly into Microsoft Teams and Microsoft 365 Copilot Chat, explain the underlying infrastructure provisioned by Azure Bot Service, configure dedicated Entra ID Agent Identities, enforce multi-tenant user data isolation, and manage deployment lifecycle scopes across developer testing and enterprise tenant admin approval workflows.

---

## 1. Enterprise Distribution: Meeting Users Where They Work

* **The Portal Adoption Barrier:** Enterprise workers spend their operational day within collaboration hubs—specifically **Microsoft Teams**, **M365 Chat**, and **Outlook**.
* **Frictionless Delivery:** Forcing employees to navigate to custom standalone web portals limits adoption. Publishing agents natively into the Microsoft 365 ecosystem delivers autonomous capabilities directly inside existing messaging workflows.

```
+---------------------------------------------------------------------------------+
|                       M365 AGENT PUBLISHING VALUE PROPOSITION                   |
+---------------------------------------------------------------------------------+
|  CAPABILITY          | ARCHITECTURAL MECHANISM        | ENTERPRISE BENEFIT      |
+----------------------+--------------------------------+-------------------------+
|  1. Stable Endpoint  | Dedicated, persistent URL      | Revisions do not break  |
|                      | routing through Bot Service    | existing client hooks   |
+----------------------+--------------------------------+-------------------------+
|  2. Agent Identity   | Distinct Microsoft Entra ID    | Full auditability and   |
|                      | Service Principal              | granular RBAC telemetry |
+----------------------+--------------------------------+-------------------------+
|  3. User Isolation   | Ephemeral, encrypted per-user  | Zero cross-tenant data  |
|                      | conversation state threads     | leakage or prompt bleed |
+----------------------+--------------------------------+-------------------------+
|  4. Version Control  | Explicit binding to immutable  | Dev changes do not      |
|                      | agent versions (e.g., v2)      | impact production live  |
+---------------------------------------------------------------------------------+
```

---

## 2. Infrastructure Beneath the Covers: Azure Bot Service & Entra ID

When an architect initiates publishing from the Foundry portal, Azure provisions and wires underlying integration services automatically:

```
+-----------------------------------------------------------------------+
|  MICROSOFT 365 CLIENT SURFACE (Teams / Copilot Chat / Outlook)        |
+-----------------------------------------------------------------------+
                                   |
                                   | HTTPS Messaging Webhook
                                   v
+-----------------------------------------------------------------------+
|  AZURE BOT SERVICE (Managed Azure Gateway)                            |
|  - Translates M365 Bot Framework Protocol to Foundry Agent API calls  |
|  - Manages channel state and authentication token exchange            |
+-----------------------------------------------------------------------+
                                   |
                                   | Authenticated Agent REST Payload
                                   v
+-----------------------------------------------------------------------+
|  MICROSOFT FOUNDRY AGENT SERVICE (Target Agent Version)               |
|  - Runs under dedicated Microsoft Entra ID Agent Identity             |
|  - Executes reasoning, tool calls, and Foundry IQ knowledge searches  |
+-----------------------------------------------------------------------+
```

### 2.1 Entra ID Agent Identity
* **Historical Problem:** Earlier generations of bots ran either under a broad application service principal (obscuring specific bot actions) or impersonated the end-user (failing compliance separation of duties).
* **Modern Agent Identity:** Every published agent is registered as a first-class **Agent Identity in Microsoft Entra ID**. Security teams can monitor log entries, enforce conditional access policies, and audit data retrieval actions specifically attributable to the agent.

---

## 3. Deployment Governance & Publishing Scopes

Microsoft Foundry provides an explicit two-tier governance gate before an agent becomes visible to corporate users:

```
                          AGENT PUBLISHING GOVERNANCE
                                       |
         +-----------------------------+-----------------------------+
         |                                                           |
         v                                                           v
[ DEVELOPER SCOPE ("Just for Me") ]                         [ ORGANIZATIONAL SCOPE ]
  - Instant deployment                                         - Submitted to M365 Tenant Admin
  - Visible only to author's M365 account                      - Requires approval in M365 Admin Center
  - Ideal for canary testing & integration validation          - Fleet-wide distribution to corporate teams
```

### 3.1 Developer Scope ("Just for Me")
* Bypasses administrative review.
* The agent appears instantly in the developer's personal Microsoft Teams App catalog and M365 Copilot interface for rapid verification of tools and knowledge bases.

### 3.2 Organizational Scope (Enterprise Rollout)
1. Developer submits the agent with corporate metadata (App Name, Short/Long Description, Privacy Policy URL, Terms of Service URL, and Brand Icons).
2. The agent transitions into a pending state in the **Microsoft 365 Admin Center**.
3. A Tenant Administrator navigates to **Settings > Integrated Apps (or Copilot Agents)**, audits permissions, and approves deployment to specific security groups or the entire tenant.

---

## 4. Portal Walkthrough: End-to-End Teams Deployment

```
+-------------------------------------------------------------------------------+
|                       PORTAL PUBLISHING WORKFLOW                              |
+-------------------------------------------------------------------------------+
|  1. Author Agent       | Build agent with system prompt & policy docs (RAG)   |
+------------------------+------------------------------------------------------+
|  2. Freeze Version     | Save agent configuration to lock immutable version   |
+------------------------+------------------------------------------------------+
|  3. Select Channels    | Click 'Publish' > Choose 'Microsoft Teams & M365'    |
+------------------------+------------------------------------------------------+
|  4. Configure Metadata | Supply App Name, Developer Contact, Bot Service Name |
+------------------------+------------------------------------------------------+
|  5. Choose Scope       | Select 'Just for Me' (Dev) or 'Organization' (Admin) |
+------------------------+------------------------------------------------------+
|  6. Test in Surface    | Open Teams > Apps > Initiate interactive chat session|
+-------------------------------------------------------------------------------+
```

### 4.1 Step-by-Step Configuration Details:
1. **Define Knowledge Base:** In **Build > Agents**, attach enterprise policy files (e.g., `IT_Security_Policy.txt` and `Remote_Work_Policy.txt`) via File Search.
2. **Test Baseline:** Query laptop password rules in the Foundry Playground to verify accurate citation generation.
3. **Trigger Publish:** Click the **Publish** button in the top navigation header.
4. **Target Version:** Select immutable target version (e.g., `Version 2`).
5. **Channel Selection:** Check **Teams and Microsoft 365**.
6. **Azure Bot Provisioning:** Enter display names; review the automatically populated Azure Bot Service resource identifier.
7. **Scope Selection:** Select **Just for me** for immediate personal testing.
8. **Verify in Teams:** Open Microsoft Teams, navigate to **Apps**, locate the agent under personal apps, and submit test prompts.
9. **Verify in Copilot Chat:** Open M365 Copilot, summon the agent via `@EnterpriseKnowledgeAgent`, and execute multi-turn policy queries.

---

## 5. Summary & Verification Checklist

### 5.1 Key Takeaways

* **Frictionless Distribution:** Meeting enterprise users within Microsoft Teams and M365 Copilot Chat drives high adoption without requiring custom web frontends.
* **Automated Plumbing:** The Foundry portal automatically provisions an **Azure Bot Service** instance to handle routing, channel formatting, and protocol negotiation.
* **Auditable Agent Identity:** Published agents receive distinct Entra ID identities, ensuring enterprise security teams retain full auditability over automated actions.
* **Tenant Governance:** Enterprise-wide deployments are gated behind administrative approval in the Microsoft 365 Admin Center.

### 5.2 Practical Verification Checklist

| Status | Verification Step | Expected Outcome |
| :---: | :--- | :--- |
| [ ] | Freeze Agent Version | Target agent saved and stamped with clean version number (e.g., v2). |
| [ ] | Portal Publish Trigger | Publish dialog opens with Teams and Microsoft 365 channels selected. |
| [ ] | Azure Bot Service Provisioning | Bot Service container generated without resource group permission conflicts. |
| [ ] | Developer Canary Deployment | Agent successfully published under "Just for Me" scope. |
| [ ] | Teams Client Verification | Agent appears in Teams Apps menu and responds to interactive chat. |
| [ ] | M365 Copilot Summoning | Agent invocable via `@AgentName` in Microsoft 365 Copilot Chat. |
| [ ] | Multi-Tenant Data Isolation | Separate user accounts verified to have independent, isolated conversation histories. |
