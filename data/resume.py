# -*- coding: utf-8 -*-
"""The public resume: the single source for the Resume and Experience pages.

Clients of IBM and Kyndryl are described, never named. Blue Sail
Technologies is the company its owner founded in January 2025.
Every line is something its owner can talk about for ten minutes.
"""

NAME = "Anthony McAniff"
HEADLINE = "Infrastructure and Platform Engineering Lead"
KEYWORDS = ("Hybrid cloud · OpenShift · OpenStack · Kubernetes · Ansible · AWS · Azure · "
            "Google Cloud · AI infrastructure · financial markets")
LOCATION = "New York City"
LINKS = [
    ("linkedin.com/in/anthony-mcaniff", "https://www.linkedin.com/in/anthony-mcaniff/"),
    ("github.com/mcman2017", "https://github.com/mcman2017"),
]

SUMMARY = (
    "I have 20 years running large enterprise distributed systems where "
    "downtime costs money. Twelve were on Wall Street, at Fidessa and "
    "Tradeweb, keeping trading platforms and client FIX connectivity up on "
    "Unix and Linux. Since 2019, at IBM and Kyndryl, the work has been hybrid "
    "cloud: OpenShift, OpenStack and automation for financial-services, "
    "healthcare and government clients across on-prem data centers, AWS, "
    "Azure, Google Cloud and IBM mainframe. I prove a technology on my own "
    "platform before I deploy it in the enterprise. Since January 2025 that "
    "platform has been Blue Sail Technologies, the AI-native company I "
    "founded: hybrid cloud from the start. I lead through programs, "
    "incident bridges and client work, and stay in the code."
)

# (bold lead-in, rest of the line)
RESULTS = [
    ("Kyndryl.",
     "Automated firmware updates across 2,000+ servers in 20 OpenStack clusters "
     "and three data centers, cut the delivery of an OpenShift cluster from six "
     "months or more to about an hour, and led the bridge that recovered a "
     "production OpenStack cloud from a Sev-1 storage failure."),
    ("IBM.",
     "Provisioned self-managed OpenShift on Azure Government through pipelines "
     "I built, ran Ceph storage for a Fortune 100 enterprise, and patched Red "
     "Hat Enterprise Linux in air-gapped data centers."),
    ("Tradeweb.",
     "Built Spiderweb, the Node.js and React monitor that emailed clients when "
     "their FIX connection went down, taking connection uptime from 70% to 99%, "
     "and led the two-year program that moved client connections to SHA-256."),
    ("Fidessa.",
     "Eight years supporting live trading for 50+ hosted client firms on Unix: "
     "led critical-response teams in outages, stood on trading floors on IPO "
     "days, and built FIX connectivity to NASDAQ and NYSE."),
    ("Blue Sail Technologies.",
     "Founded an AI-native company whose platform was hybrid cloud from the "
     "start, and built a pilot-light disaster-recovery site on AWS whose "
     "failover and failback I demonstrated live."),
]

# (issuer, names, year)
CERTS = [
    ("AWS Certified", ["CloudOps Engineer \u2013 Associate", "AI Practitioner",
                       "AI Business Strategist", "Cloud Practitioner"], "2026"),
    ("Google Cloud", ["Generative AI Leader", "Cloud Digital Leader"], "2026"),
    ("Microsoft Certified", ["Azure Fundamentals"], "2023"),
]

SKILLS = [
    ("Platforms",
     "Red Hat OpenShift and OpenStack, Kubernetes, VMware, Ceph and "
     "Rook-Ceph, Docker, Podman, Helm"),
    ("Automation",
     "Ansible and Ansible Automation Platform, Terraform, Dell iDRAC firmware "
     "automation, Argo CD, Flux, GitHub Actions, GitLab CI, Jenkins, BMC "
     "Control-M"),
    ("Cloud",
     "AWS (EC2, VPC, IAM, S3, CloudFormation, Lambda, Step Functions), Azure "
     "and Azure Government, Google Cloud, IBM Cloud, Cloudflare"),
    ("Operating systems",
     "Red Hat Enterprise Linux, Ubuntu, Solaris and other Unix"),
    ("Security",
     "HashiCorp Vault, External Secrets, Keycloak (OIDC), cert-manager, TLS "
     "automation, air-gapped delivery"),
    ("Observability",
     "Splunk, Prometheus, Grafana, Elasticsearch, Alertmanager"),
    ("AI infrastructure",
     "LLM serving (Ollama, NVIDIA NIM), LLM gateway, guard proxies, Qdrant, "
     "pgvector, RAG, MCP"),
    ("Languages",
     "Bash, Python, Perl, Tcl, JavaScript (Node.js, React) and Ansible by "
     "hand; TypeScript, Go and Rust via AI coding agents I review"),
    ("Markets",
     "FIX, exchange and market-data connectivity, trading-floor support"),
]

# era groups the roles on the Experience page. "stack" is shown on the site
# under each role; the PDF leaves it to the skills table.
JOBS = [
    {
        "key": "kyndryl",
        "era": "enterprise",
        "org": "Kyndryl",
        "title": "Enterprise Platform Architect",
        "place": "New York, NY",
        "dates": "Nov 2021 \u2013 Present",
        "note": "IBM\u2019s managed infrastructure services business until the "
                "November 2021 spin-off. Hybrid cloud for regulated clients: "
                "Red Hat OpenStack (legacy OpenStack 16 included), OpenShift, "
                "and Kubernetes with operators written in Go.",
        "stack": "Red Hat OpenStack, OpenShift, Kubernetes, Ceph, VMware, "
                 "Ansible, Terraform, Helm, Argo CD, Dell iDRAC, Go operators, "
                 "AWS",
        "bullets": [
            "Automated firmware updates with Ansible and Dell iDRAC across "
            "2,000+ Dell PowerEdge servers, 20 OpenStack clusters and three "
            "data centers at a financial-services enterprise, with playbooks "
            "run in production on OpenStack 16, 17 and 18.",
            "Automated OpenShift cluster creation with Ansible, Terraform and "
            "Helm for a healthcare provider, towards click-to-order "
            "provisioning: a process that took six months or more now "
            "completes in about an hour, depending on cluster size.",
            "Tier-3 escalation engineer for Sev-1 production incidents at a "
            "financial-services client. Led the bridge when a Ceph OSD failure "
            "took a production OpenStack cluster read-only, diagnosed the "
            "storage layer and restored service.",
            "Built Argo CD compliance and drift detection in AWS for a "
            "multi-cluster, multi-data-center OpenShift fleet, replacing manual "
            "configuration audits, and automated TLS certificate rotation "
            "across the same fleet.",
        ],
    },
    {
        "key": "bluesail",
        "era": "bluesail",
        "org": "Blue Sail Technologies",
        "title": "Founder and Principal Engineer",
        "place": "New York, NY",
        "dates": "Jan 2025 \u2013 Present",
        "note": (
            "AI-native company I founded and run alongside my full-time role "
            "at Kyndryl. Hybrid cloud from the start: a distributed Kubernetes "
            "cluster on-prem through December 2026, integrated with AWS, Azure "
            "and Google Cloud."
        ),
        "stack": "Kubernetes, Rook-Ceph, HashiCorp Vault, Keycloak, Flux, "
                 "Ansible Automation Platform, Splunk, AWS, Azure, Google "
                 "Cloud, Cloudflare, TypeScript and Go through AI coding agents",
        "bullets": [
            "Built a pilot-light disaster-recovery site on AWS for a live "
            "site, its language model still served on-prem, and demonstrated "
            "failover and failback on the real hostname: the maintenance page "
            "was up for 35 and 38 seconds in the runs I measured.",
            "Prove technologies before enterprise deployment, a practice I "
            "have kept on my own platform since my Fidessa years: a Node.js "
            "application before Spiderweb at Tradeweb, OpenShift and Ansible "
            "Automation Platform before IBM and Kyndryl, and most recently an "
            "Ansible Automation Platform set up like an enterprise estate, "
            "with Splunk and 11 dashboards over its logs.",
            "Ran the on-prem side like production: Kubernetes, Rook-Ceph, "
            "Vault (three-node Raft), Keycloak and Flux deploying only from "
            "signed merges; 70 namespaces and 364 running pods, with encrypted "
            "backups to Google Cloud every six hours.",
            "Designed llm-gateway after conflicting model settings forced 288 "
            "model reloads a day and the GPU node ran out of memory: a "
            "priority-lane proxy with a model allowlist and an explicit busy "
            "contract, shared by 19 tenants.",
            "Built quantum-ready, a Kubernetes operator in Go that grades a "
            "cluster\u2019s post-quantum readiness (six CRDs, conversion webhook, "
            "Helm chart, OLM bundle), with AI coding agents working to my plan, "
            "review and gated live steps.",
        ],
    },
    {
        "key": "ibm",
        "era": "enterprise",
        "org": "IBM",
        "title": "Enterprise Cloud Architect",
        "place": "New York, NY",
        "dates": "Sept 2019 \u2013 Nov 2021",
        "note": "Red Hat Enterprise Linux, Ansible automation and OpenShift "
                "for enterprise and government clients, on-prem and in the "
                "cloud.",
        "stack": "Red Hat Enterprise Linux, Red Hat Satellite, OpenShift, "
                 "Ansible, Rook-Ceph, Bash, Python, Azure Government",
        "bullets": [
            "Built infrastructure-as-code pipelines (Bash, Python) on Azure "
            "Government to provision self-managed OpenShift on VMs.",
            "Patched and upgraded RHEL in air-gapped data centers (Red Hat "
            "Satellite) and wrote the secure delivery procedures.",
            "Designed load balancing, ingress and egress controls for "
            "production OpenShift applications serving a government client.",
            "Operated production Ceph storage with the Rook-Ceph operator for "
            "Kubernetes workloads at a Fortune 100 enterprise.",
        ],
    },
    {
        "key": "axoni",
        "era": "enterprise",
        "org": "Axoni",
        "title": "Software Engineer",
        "place": "New York, NY",
        "dates": "Aug 2019 \u2013 Sept 2019",
        "note": "Early-stage blockchain company of under 100 people. I trained "
                "on AWS from April 2019, then worked only on AWS here.",
        "stack": "AWS (VPC, EC2), Terraform, containers",
        "bullets": [
            "Provisioned multi-tier AWS VPC environments with Terraform and "
            "deployed containerized services for a trade-clearing ledger.",
        ],
    },
    {
        "key": "tradeweb-vp",
        "era": "wall-street",
        "org": "Tradeweb Markets",
        "title": "Vice President, Production Engineering",
        "place": "New York, NY",
        "dates": "Mar 2017 \u2013 Apr 2019",
        "stack": "Linux, Node.js, React, Oracle, FIX, BMC Control-M, "
                 "Prometheus, Grafana, Splunk, Elasticsearch",
        "bullets": [
            "Designed, built and shipped Spiderweb, a Node.js and React "
            "application on a distributed Oracle database that monitored "
            "client FIX connections and emailed clients when theirs went down, "
            "taking client connection uptime from 70% to 99%.",
            "Owned production FIX onboarding for Bloomberg TOMS and ETOMS, ION "
            "and Tradewest: coding, regression testing and launch in weekend "
            "and off-hours cutover windows, contributing to a 25%+ rise in "
            "platform trade volume.",
            "Ran and extended the observability stack (Prometheus, Grafana, "
            "Splunk, Elasticsearch) across client connections to tier-1 "
            "banks, asset managers and hedge funds.",
            "Migrated 500+ production monitoring and reporting jobs from a "
            "legacy scheduler to BMC Control-M.",
        ],
    },
    {
        "key": "tradeweb-avp",
        "era": "wall-street",
        "org": "Tradeweb Markets",
        "title": "Assistant Vice President, DevOps Engineering",
        "place": "New York, NY",
        "dates": "Mar 2015 \u2013 Mar 2017",
        "stack": "Linux, FIX, TLS and certificates, Bitbucket, Bamboo, Jira",
        "bullets": [
            "Led a two-year FIX and API hardening program across the trading "
            "platform: audited client connection security, closed certificate "
            "and authentication weaknesses, and migrated client cryptography "
            "from SHA-1 and MD5 to SHA-256.",
            "Moved source control and CI/CD from PVCS to Bitbucket, Bamboo and "
            "Jira, and automated build and deployment.",
            "Built compliance alerting to meet client SLAs, cyber-security "
            "agreements and banking regulatory reporting.",
        ],
    },
    {
        "key": "fidessa-senior",
        "era": "wall-street",
        "org": "Fidessa",
        "title": "Senior DevOps and FIX Connectivity Engineer",
        "place": "New York, NY",
        "dates": "Aug 2012 \u2013 Mar 2015",
        "stack": "Unix (Solaris), Perl, Tcl, Db2, FIX, UDP market data",
        "bullets": [
            "Led critical-response teams during high-impact outages, "
            "coordinating with US and international trading firms. Declared "
            "self-help and suspended data feeds when exchanges and ECNs had "
            "outages (NASDAQ, NYSE, ICE, CME, LSE).",
            "Built an 800+ line Perl back-office monitoring and reporting "
            "program on a Db2 in-memory database that caught trade-flow "
            "anomalies before they reached clients, and a Solaris monitoring "
            "platform covering 50+ hosted client trading firms.",
            "Built and maintained global FIX connections across the Americas, "
            "Europe and Asia and market-data distribution on a UDP "
            "publish-subscribe model; on call through European and Asian "
            "market hours.",
        ],
    },
    {
        "key": "fidessa-support",
        "era": "wall-street",
        "org": "Fidessa",
        "title": "Production Support Engineer, Trading Systems",
        "place": "New York, NY",
        "dates": "Jan 2007 \u2013 Aug 2012",
        "stack": "Unix, Tcl, FIX",
        "bullets": [
            "On-site production support for institutional brokers during "
            "market-maker IPO events, owning trading-floor incident response "
            "under live market conditions.",
            "Implemented and tuned FIX trading connections to NASDAQ and NYSE "
            "through certification, conformance testing and cutover, and coded "
            "Bluebox algorithmic strategies in Tcl.",
            "Wrote the technical post-mortems clients received after outages; "
            "investigated ACT, OATS and trade-through exceptions.",
        ],
    },
]

EDUCATION = [
    ("M.S. Computer Science, Stevens Institute of Technology",
     "Dec 2006",
     "GPA 3.75, Dean\u2019s Honor List, Upsilon Pi Epsilon. Teaching assistant: "
     "data structures and algorithms (C++), Java, databases."),
    ("B.A. English Literature, New York University", "", ""),
]
