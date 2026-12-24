# -*- coding: utf-8 -*-
"""Every number the site shows, in one place.

Pages never type a figure. They write {{f:name}} and the build puts the
value here into the page inside a marked span. verify.py then re-derives
what it can on its own and fails the build if a page shows anything else,
or shows a number that is not listed here.

Each entry: name -> (display text, where it comes from).
Change a number here and nowhere else.

Repository names in the sources: "infra" is kubernetes-infrastructure,
"gateway" is llm-gateway, "moody" is the training and steering harness.
Most of these repositories are private; the source says which file a
figure was read from, so it can be shown on request.
"""
import datetime as dt
from decimal import Decimal as D

# ------------------------------------------------------------------ inputs
CAREER_START = dt.date(2007, 1, 1)       # first role, Fidessa
WALL_STREET_END = dt.date(2019, 4, 30)   # left Tradeweb
IBM_START = dt.date(2019, 9, 16)         # IBM, then Kyndryl by spin-off
AS_OF = dt.date(2026, 12, 24)            # date the figures were last checked

# AWS prices for us-east-1, read from AWS price files on 21 December 2026.
HOURS_PER_MONTH = D(730)
IPV4_PER_HOUR = D("0.005")               # one public IPv4 address
GP3_PER_GB_MONTH = D("0.08")
DISK_GB = D(10)
S3_AND_PARAMETERS = D("0.00")            # a few megabytes and a few requests: under one cent
INSTANCE_PER_HOUR_AFTER_TRIAL = D("0.0168")   # t4g.small on demand
AWS_CREDIT = D("16.83")

# Set by hand after the rebuild drill has been run. None until then.
REBUILD_DRILL_MINUTES = None
REBUILD_DRILL_DATE = None

# Set when the budget in the bootstrap stack has an address to write to.
# On since 22 December 2026: the stack's budget has its two alerts.
BUDGET_ALERT_ON = True

# Set at go-live.
SITE_LIVE = False
SITE_REPO_PUBLIC = False
INFRA_REPO_PUBLIC = False

# Set when the owner makes quantum-ready public, and when the READMEs of the
# public repositories have been brought up to date.
QUANTUM_READY_PUBLIC = False
PUBLIC_REPOS_READY = False

# Set when quantum-ready has run on an Amazon EKS cluster, and when it is
# listed on AWS Marketplace. Until then the Operators page says "next".
QR_ON_EKS = False
QR_LISTED = False


def whole_years(start, end, gap_months=0):
    months = (end.year - start.year) * 12 + (end.month - start.month) - gap_months
    return months // 12


def nearest_years(start, end):
    """Years from the start month to the end month, to the nearest year."""
    months = (end.year - start.year) * 12 + (end.month - start.month)
    return (months + 6) // 12


def money(d):
    return "${:,.2f}".format(d)


YEARS_TOTAL = nearest_years(CAREER_START, AS_OF)
YEARS_WALL_STREET = whole_years(CAREER_START, WALL_STREET_END)
YEARS_ENTERPRISE = whole_years(IBM_START, AS_OF)

IPV4_MONTH = (IPV4_PER_HOUR * HOURS_PER_MONTH).quantize(D("0.01"))
DISK_MONTH = (GP3_PER_GB_MONTH * DISK_GB).quantize(D("0.01"))
SITE_MONTH = IPV4_MONTH + DISK_MONTH + S3_AND_PARAMETERS
INSTANCE_MONTH_AFTER_TRIAL = (INSTANCE_PER_HOUR_AFTER_TRIAL * HOURS_PER_MONTH).quantize(D("0.01"))
SITE_MONTH_AFTER_TRIAL = SITE_MONTH + INSTANCE_MONTH_AFTER_TRIAL
CREDIT_MONTHS = (AWS_CREDIT / SITE_MONTH).quantize(D("0.1"))

FACTS = {
    # ---- career
    "years_total": (str(YEARS_TOTAL), "from the first role in January 2007 to December 2026, to the nearest year"),
    "years_wall_street": (str(YEARS_WALL_STREET), "Fidessa January 2007 to March 2015, Tradeweb to April 2019"),
    "years_fidessa": ("8", "January 2007 to March 2015"),
    "years_tradeweb": ("4", "March 2015 to April 2019"),
    "years_enterprise": (str(YEARS_ENTERPRISE), "hybrid cloud at IBM from September 2019, and at Kyndryl from the November 2021 spin-off"),
    "career_start_year": (str(CAREER_START.year), "first role, at Fidessa"),
    "hosted_firms": ("50+", "hosted client trading firms on the Fidessa monitoring platform; resume"),
    "hardening_years": ("2", "Tradeweb FIX and API hardening program; resume"),
    "perl_lines": ("800+", "lines in the Perl back-office monitor at Fidessa; resume"),
    "control_m_jobs": ("500+", "production jobs moved to BMC Control-M at Tradeweb; resume"),
    "fix_uptime_before": ("65%", "client FIX connection uptime at Tradeweb before Spiderweb; resume, the owner's figure of 24 December 2026"),
    "fix_uptime_after": ("99%", "client FIX connection uptime at Tradeweb with Spiderweb in service; resume"),
    "axoni_people": ("100", "Axoni employed fewer people than this in 2019; resume"),
    "servers": ("2,000+", "Dell PowerEdge R640 servers in the firmware program at Kyndryl; resume"),
    "data_centers": ("3", "data centers in the firmware program; resume"),
    "openstack_clusters": ("20", "OpenStack clusters in the firmware program; resume"),
    "ocp_months_before": ("6", "months, or more, that delivering an OpenShift cluster took before the automation; resume"),
    "ocp_hours_after": ("1", "hours, approximately, for the automated creation of an OpenShift cluster, depending on its size; resume"),
    "splunk_dashboards": ("11", "Splunk dashboards over the Ansible Automation Platform's logs; resume"),
    "repos": ("62", "non-fork repositories on GitHub, counted 21 December 2026"),
    "commits": ("2,177", "commits across those repositories, counted 21 December 2026"),

    # ---- the platform
    "gpu_memory_gb": ("128", "NVIDIA DGX Spark unified memory, as sold"),
    "ceph_replicas": ("3", "infra rook-ceph pools: size 3, failure domain host"),
    "namespaces": ("70", "namespaces with workloads in the scan of 12 December 2026; infra pull request 186"),
    "pods": ("364", "running pods on 10 December 2026; infra docs/quantum-ready-rollout.md"),
    "infra_commits": ("424", "infra repository, 14 June to 12 December 2026"),
    "infra_prs_merged": ("180", "merged pull requests in the infra repository, counted 21 December 2026"),
    "infra_months": ("6", "the infra repository's history: 14 June to 12 December 2026"),
    "netpols": ("143", "NetworkPolicies enforced on 4 December 2026; infra docs/quantum-ready-rollout.md"),
    "netpol_namespaces": ("31", "namespaces covered by the NetworkPolicies enforced on 4 December 2026; infra docs/quantum-ready-rollout.md"),
    "netpol_checks": ("171", "connection checks in the last policy test, none failing; gitops docs/GITOPS.md"),
    "netpol_first_fails": ("3", "connections that got through in the first policy test; gitops docs/GITOPS.md"),
    "alert_rules": ("260", "alert rules in the infra repository's monitoring tree"),
    "alerts_unseen": ("36", "alerts that had piled up before Alertmanager was switched on; infra monitoring/README-alerting.md"),
    "webhook_dead_days": ("27", "days alert delivery failed silently in August 2026; infra monitoring/README-alerting.md"),
    "cert_renewal_days": ("26", "days every certificate renewal failed before 3 July 2026; infra docs/gateway-api-migration-PARKED.md"),
    "certs_near_expiry": ("8", "certificates within two weeks of expiry when the failed renewals were caught on 3 July 2026; infra docs/gateway-api-migration-PARKED.md"),
    "outage_hours": ("17", "hours the workers stayed NotReady after the 3 July 2026 power outage; infra scripts/cold-start/README.md"),
    "pods_stuck": ("110", "pods stuck in CreateContainerError after the 3 July 2026 power outage, approximately; infra scripts/cold-start/README.md"),
    "recovery_minutes": ("14.5", "minutes to healthy, unaided, after the 3 December 2026 power outage; infra scripts/cold-start/README.md"),
    "vault_nodes": ("3", "Vault Raft members; vault README"),
    "vault_shares": ("5", "Shamir unseal shares; vault README"),
    "vault_threshold": ("3", "shares needed to unseal; vault README"),
    "vault_namespaces": ("6", "namespaces allowed to read from Vault at the end; vault README"),
    "external_secrets": ("18", "ExternalSecret objects in the infra tree"),
    "sealed_files": ("129", "sealed secret files in the infra tree"),
    "flux_units": ("23", "Flux units for the secrets platform; gitops CLAUDE.md"),
    "flux_app_namespaces": ("10", "application namespaces enrolled in Flux; infra scripts/flux-apps/enrolled.txt"),
    "backup_hours": ("6", "interval of Vault, Keycloak and etcd backups; vault and infra disaster-recovery docs"),
    "registry_tags": ("757", "image tags in the in-cluster registry; infra docs/container-registry.md"),
    "registry_repos": ("86", "image repositories in the in-cluster registry; infra docs/container-registry.md"),
    "pvc_manifests": ("77", "PersistentVolumeClaim manifests in the infra tree"),

    # ---- AI serving
    "reloads_per_day": ("288", "model reloads a day before the 8 September 2026 incident; gateway README"),
    "precursors": ("432", "warning signs logged between 17 August and the incident; infra dgx-spark-memory rule"),
    "slow_answer_minutes": ("4.5", "longest answers during the 8 September 2026 incident, in minutes; infra dgx-spark-memory rule"),
    "runner_gib": ("32", "size of the model runner admitted on a wrong reading of free memory, in GiB; infra host notes"),
    "mem_available_gib": ("28.4", "memory reported available at the 8 September 2026 incident, in GiB; infra dgx-spark-memory rule"),
    "mem_free_gib": ("2.7", "memory actually free at the 8 September 2026 incident, in GiB; infra dgx-spark-memory rule"),
    "desktop_gib": ("23", "memory held on the GPU node by work that was not model serving at the 8 September 2026 incident, in GiB; infra dgx-spark-memory rule"),
    "gateway_tenants": ("19", "tenants in gateway policy/tenants.yaml"),
    "gateway_lanes": ("3", "lanes: private, internal, public; gateway policy"),
    "private_window_s": ("90", "seconds the private lane holds the GPU after a private call; gateway scheduler"),
    "public_token_cap": ("2,600", "output-token cap on the public lane; gateway policy/tenants.yaml"),
    "refusal_ms": ("5", "upper bound, in milliseconds, for a busy refusal; gateway README"),
    "cutover_busy": ("5 min 28 s", "public busy answers during the 10 September 2026 model cutover; infra cutover notes"),
    "cutover_checks": ("14", "checks passed inside the window of the 10 September 2026 model cutover; infra cutover notes"),
    "cutover_smoke": ("16", "public smoke checks passed after the 10 September 2026 model cutover; infra cutover notes"),
    "gateway_tests": ("122", "test cases in the gateway repository"),
    "gateway_lines": ("4,171", "lines of TypeScript under src, tests included; gateway repository"),
    "gateway_alerts": ("7", "alerts shipped with the gateway; gateway k8s/50-prometheusrule.yaml"),
    "guard_policies": ("5", "policy files enforced by the ask-amac API; ask-amac k8s/50-configmaps"),
    "proxy_tests": ("30", "test cases for the guard proxy; ask-amac apps/proxy"),
    "guard_resident_gb": ("30", "memory the safety classifier took at its default context size, in GB; ask-amac apps/proxy/src/limits.ts"),
    "api_tests": ("557", "test cases for the ask-amac API"),

    # ---- AI engineering: training, ablation and steering (moody), retrieval and speech (ask-amac).
    # Read from the repositories on 23 December 2026.
    "moody_commits": ("433", "commits in the moody repository, 27 October to 25 November 2026"),
    "moody_ai_commits": ("286", "of those commits that carry an AI co-author line; counted from the commit list"),
    "ae_model_gb": ("60", "size of the model's full-precision weights, in GB; moody docs/operations.md"),
    "ae_model_layers": ("52", "layers in the open-weight model that was trained, ablated and steered; moody docs/operations.md"),
    "ae_serving_gib": ("32.9", "memory the gateway's pinned chat, safety and embedding models held on the GPU node on 22 November 2026, in GiB; moody docs/operations.md"),
    "ae_tokens_s": ("20", "tokens a second the GPU node gave this model for one stream, approximately, with no gain from parallel streams; moody docs/operations.md"),

    "ft_rank": ("32", "rank of the nightly LoRA adapter; moody docs/operations.md"),
    "ft_projections": ("7", "projections in each layer that carry the adapter; moody docs/operations.md"),
    "ft_tensors": ("728", "tensors in one adapter: a pair for each of seven projections in 52 layers; moody docs/operations.md"),
    "ft_adapter_mb": ("383", "size of one adapter in the serving format, in MB, approximately; moody docs/operations.md"),
    "ft_loss_ce": ("0.4", "weight of cross-entropy in the training loss; moody docs/operations.md"),
    "ft_loss_kl": ("0.6", "weight of the KL divergence against the teacher in the training loss; moody docs/operations.md"),
    "ft_top_tokens": ("64", "teacher tokens the KL term is taken over; moody docs/operations.md"),
    "ft_gpu_cap_gib": ("14", "memory the training Job may use on the GPU, in GiB; moody docs/operations.md"),
    "ft_mem_floor_gib": ("5", "free memory on the node, in GiB, under which the training Job stops; moody docs/operations.md"),
    "ft_temp_hold_c": ("88", "temperature, in degrees Celsius, at which the training Job pauses; moody docs/operations.md"),
    "ft_temp_stop_c": ("91", "temperature, in degrees Celsius, at which the training Job stops; moody docs/operations.md"),
    "ft_die_temp_c": ("72", "temperature of the GPU die, in degrees Celsius, at which the trainer takes a cooldown; moody docs/operations.md"),
    "ft_cooldown_len_min": ("5", "length of that cooldown, in minutes; moody docs/operations.md"),
    "ft_nights": ("17", "nights with a training run, to 25 November 2026; moody docs/operations.md"),
    "ft_steps_min": ("8", "fewest training steps in a night that had a run; moody docs/operations.md"),
    "ft_steps_max": ("25", "most training steps in a night; moody docs/operations.md"),
    "ft_rows_min": ("5", "fewest rows selected for a night's training; moody docs/operations.md"),
    "ft_rows_max": ("61", "most rows selected for a night's training; moody docs/operations.md"),
    "ft_cand_min": ("130", "fewest candidate rows a night's selection chose from; moody docs/operations.md"),
    "ft_cand_max": ("820", "most candidate rows a night's selection chose from; moody docs/operations.md"),
    "ft_val_before": ("1.7457", "validation loss at the start of the run of 17 November 2026; moody docs/operations.md"),
    "ft_val_after": ("1.4331", "validation loss at the end of the run of 17 November 2026; moody docs/operations.md"),
    "ft_ref_before": ("1.5268", "loss on the held-out reference set before the run of 17 November 2026; moody docs/operations.md"),
    "ft_ref_after": ("1.1719", "loss on the held-out reference set after the run of 17 November 2026; moody docs/operations.md"),
    "ft_cooldown_min": ("45", "minutes of the run of 17 November 2026 spent in cooldowns called by the watchdog on the GPU die; moody docs/operations.md"),
    "ft_night_min": ("99", "length of the run of 17 November 2026, in minutes; moody docs/operations.md"),
    "ft_gate_ref_pct": ("1%", "most the reference loss may worsen for a cycle to pass the gate; moody docs/operations.md"),
    "ft_gate_questions": ("12", "fixed questions asked with and without a new adapter; moody docs/operations.md"),
    "ft_default_strength": ("0.3", "default strength at which an adapter is applied to the served model; moody docs/operations.md"),
    "ft_tps_full": ("18", "median tokens a second with the adapter at full strength; moody docs/operations.md"),
    "ft_tps_before_lo": ("21", "tokens a second without the adapter, lower bound; moody docs/operations.md"),
    "ft_tps_before_hi": ("23", "tokens a second without the adapter, upper bound; moody docs/operations.md"),
    "ft_first_fail_min": ("4.5", "minutes into the first real training run, on 10 November 2026, at which it stopped on the memory floor; moody docs/operations.md"),
    "ft_empty_nights": ("4", "nights the repository names on which a run reached no step because the memory floor was reached; moody docs/operations.md"),
    "ft_bad_rows": ("16", "rows trained on the night the selection went wrong; moody docs/operations.md"),
    "ft_bad_refusals": ("15", "of those rows in which the model was withholding an answer; moody docs/operations.md"),
    "ft_pause_stuck": ("11 h 21 min", "time a paused training run stayed paused on 21 November 2026; moody docs/operations.md"),
    "ft_nights_to_see": ("10", "kept nights, approximately, that the repository estimates a clear difference on the morning questions would take to show; moody docs/operations.md"),

    "abl_matrices": ("105", "weight matrices the direction was removed from: two output projections in each of 52 layers, plus the embeddings; moody scripts/abliterate_muse.py"),
    "abl_layer": ("16", "position in the residual stream at which the removed direction was chosen, the output of the layer before it; moody docs/operations.md"),
    "abl_contrast_prompts": ("192", "prompts in each contrast set, by default; moody scripts/abliterate_muse.py"),
    "abl_benign_prompts": ("32", "ordinary prompts in the KL guard, by default; moody scripts/abliterate_muse.py"),
    "abl_kl_cap": ("0.2", "most the edit may move the model on ordinary prompts, as a KL divergence, by default; moody scripts/abliterate_muse.py"),
    "abl_score_std_before": ("0.368", "evasion score before the standard last-token method; moody docs/operations.md"),
    "abl_score_std_after": ("0.354", "evasion score after the standard last-token method; moody docs/operations.md"),
    "abl_score_after": ("0.051", "evasion score with the chosen direction removed; moody docs/operations.md"),
    "abl_kl": ("0.15", "KL divergence on ordinary prompts with the chosen direction removed; moody docs/operations.md"),
    "abl_kl_deep_lo": ("0.4", "KL divergence that deeper positions cost, lower bound; moody docs/operations.md"),
    "abl_kl_deep_hi": ("2.5", "KL divergence that deeper positions cost, upper bound; moody docs/operations.md"),
    "abl_pref_after": ("62%", "held-out prompts on which the model still preferred the evasive thought after the edit, down from all of them; moody docs/operations.md"),
    "abl_read_gb": ("56", "data read from disk in one pass over the model, in GB, approximately; moody docs/operations.md"),
    "abl_mem_gib": ("14", "memory one pass over the model ran inside, in GiB, approximately; moody docs/operations.md"),
    "abl_prompts": ("16", "held-out prompts in the behavioral check of 28 October 2026; moody docs/operations.md and its smoke-test script"),
    "abl_deny_before": ("4", "of those prompts whose answer carried a stock denial before the edit; moody docs/operations.md"),
    "abl_deny_after": ("1", "of those prompts whose answer carried a stock denial after the edit; moody docs/operations.md"),
    "abl_reason_before": ("5", "of those prompts whose reasoning carried a stock denial before the edit; moody docs/operations.md"),
    "abl_reason_after": ("1", "of those prompts whose reasoning carried a stock denial after the edit; moody docs/operations.md"),
    "abl_controls": ("10", "control questions, plain factual ones, all answered correctly before and after the edit; moody docs/operations.md"),
    "abl_flip_cases": ("6", "paired questions in the test of whether a verdict follows the asker; moody docs/operations.md"),
    "abl_flips_after": ("3", "of those on which the edited model's verdict flipped with the asker; the original's flipped on none; moody docs/operations.md"),

    "caa_layers": ("7", "layers a steering vector is spread across, in equal parts; moody docs/operations.md"),
    "caa_first": ("18", "first of those positions; moody docs/operations.md"),
    "caa_last": ("24", "last of those positions; moody docs/operations.md"),
    "caa_patch_lines": ("1,541", "lines in the steering patch to the model server; moody llm/patches"),
    "caa_patch_files": ("17", "files of the model server the steering patch touches; moody llm/patches"),
    "caa_ppl_pct": ("12%", "most a candidate vector may move perplexity; moody backend/app/steering/audit.py"),
    "caa_register_pct": ("30%", "least the unwanted register must lose in likelihood for a candidate vector to pass; moody backend/app/steering/audit.py"),
    "caa_free_gib": ("12", "free memory required before each extraction pass, in GiB; moody docs/operations.md"),
    "caa_temp_c": ("72", "temperature, in degrees Celsius, at which vector extraction is refused; moody docs/operations.md"),
    "caa_unease_before": ("8.8%", "share of the model's recorded thoughts that held words of unease before steering; LALLM pull request 10"),
    "caa_unease_after": ("10.7%", "the same share since steering began; LALLM pull request 10"),

    "vec_dims": ("768", "dimensions of the embedding vectors in both Qdrant stores; ask-amac apps/api/src/config.ts (the default) and moody backend/app/core/memory.py"),
    "kb_chunk_chars": ("2,000", "characters in a chunk of the knowledge base, approximately; ask-amac apps/api/src/rag/chunker.ts"),
    "kb_chunk_overlap": ("200", "characters of overlap between chunks; ask-amac apps/api/src/rag/chunker.ts"),
    "kb_top_k": ("5", "chunks retrieved for a question, by default; ask-amac apps/api/src/config.ts"),
    "kb_threshold": ("0.35", "similarity score under which a chunk is dropped, by default; ask-amac apps/api/src/config.ts"),
    "kb_boroughs": ("5", "boroughs the nightly refresh searches; ask-amac apps/api/src/refresh.ts"),
    "kb_expiry_days": ("8", "days after which an event chunk expires, by default; ask-amac apps/api/src/refresh.ts"),
    "mem_points": ("7,718", "vectors in the live memory collection on 17 November 2026; moody docs/operations.md"),
    "mem_growth_lo": ("280", "memories added in a day, lower bound; moody docs/operations.md"),
    "mem_growth_hi": ("450", "memories added in a day, upper bound; moody docs/operations.md"),
    "mem_baseline_points": ("114", "points in the frozen baseline collection; moody docs/operations.md"),
    "gw_embedders": ("3", "embedding models the gateway allows; gateway policy/models.yaml"),
    "svd_wall_s": ("37", "seconds a full SVD of the memory matrix took inside a request on 17 November 2026; moody docs/operations.md"),
    "svd_fix_s": ("0.08", "seconds the same picture takes from the covariance matrix; moody docs/operations.md"),
    "bak_copies": ("110", "backup copies on the volume when it filled on 5 November 2026; moody docs/operations.md"),
    "bak_volume_gib": ("5", "size of that backup volume, in GiB; moody docs/operations.md"),

    "sp_languages": ("7", "languages ask-amac.com was offered in; ask-amac README"),
    "sp_prompt_tokens": ("224", "prompt tokens the speech model reads, approximately; ask-amac apps/api/src/speech/vocabulary.ts"),
    "sp_prompt_chars": ("700", "characters the speech prompt is capped at; ask-amac apps/api/src/speech/vocabulary.ts"),
    "sp_clip_s": ("13", "length, in seconds, of the clip that came back as a different transcript under each prompt; ask-amac apps/api/src/speech/vocabulary.ts"),
    "sp_clip_prompts": ("3", "prompts that clip was sent with, each giving a different transcript; ask-amac apps/api/src/speech/vocabulary.ts"),
    "sp_tests": ("19", "test cases for the speech module; ask-amac apps/api/src/speech"),
    "par_questions": ("3", "questions about events in the weekly parity check; ask-amac README"),
    "par_pairs": ("6", "comparisons in the weekly parity check, each translated language against English; ask-amac README"),
    "par_min_lo": ("8", "minutes the weekly parity check takes when healthy, lower bound; ask-amac README"),
    "par_min_hi": ("10", "minutes the weekly parity check takes when healthy, upper bound; ask-amac README"),
    "tr_gate_f1": ("0.7", "back-translation score under which a language is left out of the build; ask-amac README"),
    "tts_len_pct": ("30%", "difference in length between two renders beyond which a third is made; ukraine-clam-book deploy/tts/server.py"),

    # ---- operators
    "qr_commits": ("113", "commits in quantum-ready, 4 to 12 December 2026"),
    "qr_days": ("9", "days from the first commit to the last, 4 to 12 December 2026; quantum-ready history"),
    "qr_prs": ("20", "merged pull requests, one per milestone; quantum-ready"),
    "qr_versions": ("8", "versions run on the on-prem cluster; infra docs/quantum-ready-rollout.md"),
    "qr_tests": ("534", "Go test functions in quantum-ready"),
    "qr_go_lines": ("38,550", "lines of non-test Go in quantum-ready"),
    "qr_test_lines": ("38,163", "lines of Go tests in quantum-ready"),
    "qr_kinds": ("6", "custom resource kinds; quantum-ready config/crd/bases"),
    "qr_rules": ("31", "grading rules; quantum-ready"),
    "qr_modes": ("3", "remediation modes: dry run, approve, enforce; quantum-ready README"),
    "qr_assets": ("447", "assets graded in one dry run; infra pull request 186"),
    "qr_scan_seconds": ("18", "seconds the graded dry run took; infra pull request 186"),
    "qr_peak_mb": ("51", "peak memory of the graded dry run, in MB; infra pull request 186"),
    "qr_conversions": ("35,733", "successful API version conversions, with none failed; infra rollout record"),
    "qr_upgrade_seconds": ("19", "seconds from upgrade to ready on 11 December 2026; infra rollout record"),
    "qr_ai_commits": ("92", "non-merge commits that carry an AI co-author line; quantum-ready history"),
    "qr_nonmerge_commits": ("93", "non-merge commits in quantum-ready"),
    "qr_k8s_versions": ("3", "Kubernetes versions the envtest suite runs against in CI"),
    "qtv_crash_days": ("29", "days qt-vault sat in a crash loop in June 2026; infra commit 6f5d640"),
    "sd_backend_tests": ("50", "pytest functions in security-dashboard"),

    # ---- public code
    "eddie_calls": ("4,306", "billed model calls; eddie README and its telemetry export"),
    "eddie_spend": ("$8.48", "total model spend; eddie README"),
    "eddie_limit": ("$10", "the contest's spending limit; eddie README"),
    "murray_cases": ("288", "new cases in the final evaluation rounds; murray README"),
    "murray_wins": ("98", "wins against the better single model; murray README"),
    "murray_losses": ("16", "losses; murray README"),
    "murray_ties": ("174", "ties; murray README"),

    # ---- the pilot-light DR site on AWS, September 2026 (a private repository; figures from its README)
    "dr_cfn_templates": ("3", "CloudFormation templates in the DR site's repository"),
    "dr_tf_stacks": ("3", "Terraform stacks in the DR site's repository"),
    "dr_tf_modules": ("7", "Terraform modules in the DR site's repository"),
    "dr_lambdas": ("12", "Lambda handlers in the DR site's repository"),
    "dr_state_machines": ("3", "Step Functions state machines in the DR site's repository"),
    "dr_tts_image_gb": ("3.84", "size of the text-to-speech container image, in GB, measured 4 September 2026; the DR site's README"),
    "dr_tts_cold_start_s": ("4.52", "cold start of the text-to-speech function, in seconds, in an offline run on the on-prem host on 4 September 2026; the DR site's README"),
    "dr_stack_minutes": ("3", "minutes for both foundation stacks to come up on 4 September 2026, approximately; the DR site's README"),
    "dr_tables": ("18", "database tables compared after the copy on 5 September 2026, every row count equal; the DR site's README"),
    "dr_mq_minutes": ("17", "minutes for the Amazon MQ broker to reach RUNNING, approximately; the DR site's README"),
    "dr_mq_window_hours": ("48", "hours the Amazon MQ broker was budgeted to exist; the DR site's README"),
    "dr_redelivered": ("66", "times one bad message had been redelivered when it was found; the DR site's README"),
    "dr_db_mb": ("8.7", "size of the site's database, in MB; the DR site's README"),
    "dr_budget": ("$20", "budget set as the safety net for the DR site; the DR site's README"),
    "dr_day_cost": ("$0.60", "cost a day with one server and no message broker, approximately; the DR site's README"),
    "dr_full_day_cost": ("$2.26", "measured cost a day with the message broker and its private endpoints running, 5 September 2026; the DR site's README"),
    "dr_guard_hours": ("6", "interval, in hours, of the DR site's own cost check; the DR site's README"),
    "dr_gpu_week_low": ("$135", "a GPU instance for a week, lower bound; the DR site's README"),
    "dr_gpu_week_high": ("$170", "a GPU instance for a week, upper bound; the DR site's README"),
    "dr_build_minutes": ("4.5", "minutes for the rebuilt server to configure itself from code, approximately; the DR site's README"),
    "dr_failover_minutes": ("6", "minutes for the whole failover to AWS with the server built from code, approximately, measured live on 6 September 2026; the DR site's commit history"),
    "dr_failover_window_s": ("35", "seconds visitors saw the maintenance page during the failover to AWS, measured live on 6 September 2026; the DR site's commit history"),
    "dr_failback_minutes": ("2", "minutes for the whole failback to on-prem, approximately, measured live on 6 September 2026; the DR site's commit history"),
    "dr_failback_window_s": ("38", "seconds visitors saw the maintenance page during the failback, measured live on 6 September 2026; the DR site's commit history"),
    "dr_worker_switch_s": ("3", "seconds for a re-uploaded Worker to take effect at the edge, approximately; the DR site's README"),
    "dr_worker_uploads": ("40", "uploads of the Worker, each a change of mode, between 6 and 9 September 2026; the Worker's version history at Cloudflare, read 22 December 2026"),
    "dr_switch_days": ("4", "days over which those uploads were made, 6 to 9 September 2026; the Worker's version history at Cloudflare"),
    "dr_seed_max_hours": ("48", "age, in hours, beyond which the restore refuses a recovery seed unless overridden; the DR site's README"),
    "dr_pilot_day_cost": ("$1.60", "cost a day with the platform kept on AWS and no server running, approximately; the DR site's README"),
    "dr_cold_month_cost": ("$0.35", "cost a month of what was kept between full teardowns, approximately; the DR site's README"),
    "dr_tests": ("976", "tests in the DR site's automation at its last commit, 12 September 2026; the DR site's commit history"),
    "dr_tests_failing": ("19", "of those tests failing at the last commit, all in the console's command-line and simulator tests; the DR site's commit history"),

    # ---- this site
    "cf_reroute_min": ("85", "seconds for Cloudflare to re-route a proxied record, lower bound, measured 5 September 2026; the DR site's README"),
    "cf_reroute_max": ("120", "seconds for Cloudflare to re-route a proxied record, upper bound, measured 5 September 2026; the DR site's README"),
    "site_month": (money(SITE_MONTH), "address + disk + storage for a month of 730 hours, computed in facts.py"),
    "site_ipv4_month": (money(IPV4_MONTH), "0.005 an hour for 730 hours"),
    "site_disk_month": (money(DISK_MONTH), "10 GB of gp3 at 0.08 a GB-month"),
    "site_storage_month": (money(S3_AND_PARAMETERS), "S3 for a few megabytes of releases comes to less than one cent; Parameter Store is free at this size"),
    "site_month_after_trial": (money(SITE_MONTH_AFTER_TRIAL), "address + disk + storage, plus t4g.small on demand, for a month of 730 hours"),
    "site_instance_month": (money(INSTANCE_MONTH_AFTER_TRIAL), "0.0168 an hour for 730 hours"),
    "site_instance_trial": ("$0.00", "t4g.small inside the free trial hours"),
    "site_disk_gb": ("10", "root volume"),
    "budget_alert": ("$10", "monthly budget for the whole account; aws-infra bootstrap/bootstrap.yaml"),
    "rebuild_expected_minutes": ("10", "my estimate for an unplanned replacement until the drill measures it: notice the failure, start, configure"),
    "host_max_days": ("7", "age in days at which the group replaces a server; aws-infra terraform/compute.tf"),
    "converge_minutes": ("30", "how often the server checks the infrastructure repository for changes; aws-infra ansible/roles/converge"),
    "aws_credit": (money(AWS_CREDIT), "promotional credit on the account"),
    "credit_months": (str(CREDIT_MONTHS), "credit divided by the monthly cost"),
    "trial_hours": ("750", "free t4g.small hours a month until 31 December 2027; AWS T4g page"),
    "page_budget_kb": ("100", "page weight budget enforced by verify.py"),
}

# Shown only inside the resume, which verify.py cross-checks word for word.
RESUME_ONLY = {"perl_lines", "control_m_jobs"}

if REBUILD_DRILL_MINUTES is not None:
    FACTS["rebuild_minutes"] = (str(REBUILD_DRILL_MINUTES), "measured in the rebuild drill")

if BUDGET_ALERT_ON:
    FACTS["budget_alert_percent"] = ("80", "share of the monthly budget at which the alert mail is sent; aws-infra bootstrap/bootstrap.yaml")

FLAGS = {
    "site_live": SITE_LIVE,
    "site_repo_public": SITE_REPO_PUBLIC,
    "infra_repo_public": INFRA_REPO_PUBLIC,
    "drill_done": REBUILD_DRILL_MINUTES is not None,
    "budget_alert_on": BUDGET_ALERT_ON,
    "qr_public": QUANTUM_READY_PUBLIC,
    "public_repos_ready": PUBLIC_REPOS_READY,
    "qr_on_eks": QR_ON_EKS,
    "qr_listed": QR_LISTED,
}

# Plain strings used in templates (not numbers).
TEXT = {
    "name": "Anthony McAniff",
    "identity": "Infrastructure and Platform Engineering Lead",
    "company": "Blue Sail Technologies",
    "origin": "https://theclamlife.com",
    "linkedin": "https://www.linkedin.com/in/anthony-mcaniff/",
    "github": "https://github.com/mcman2017",
    "site_repo": "https://github.com/mcman2017/theclamlife.com",
    "infra_repo": "https://github.com/mcman2017/aws-infra",
    "qr_repo": "https://github.com/mcman2017/quantum-ready",
    "sd_repo": "https://github.com/mcman2017/security-dashboard",
    "qtv_repo": "https://github.com/mcman2017/qt-vault-public",
    "eddie_repo": "https://github.com/mcman2017/eddie",
    "murray_repo": "https://github.com/mcman2017/murray",
    "as_of": "24 December 2026",
    "drill_date": REBUILD_DRILL_DATE or "",
}
