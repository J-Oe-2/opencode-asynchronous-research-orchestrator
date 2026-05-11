# Search Domain Whitelist
# Research MCP — High-Quality Source Filter
# Updated: 2026-05-04

## Usage
This file is read by the research MCP to filter search results to high-signal domains only.
Format: one domain per line (no protocol prefix). Subpath entries restrict to that path.
Lines starting with `#` are comments. Blank lines ignored.

---

## 1. Programming Languages — Official Documentation

# Python
docs.python.org
peps.python.org
pypi.org
packaging.python.org
devguide.python.org

# Rust
doc.rust-lang.org
docs.rs
crates.io
blog.rust-lang.org
rustc-dev-guide.rust-lang.org

# Go
pkg.go.dev
go.dev
tip.golang.org

# JavaScript / TypeScript / Node
nodejs.org/en/docs
tc39.es
developer.mozilla.org
deno.com/runtime/manual
bun.sh/docs

# C / C++
cppreference.com
isocpp.org
gcc.gnu.org
clang.llvm.org

# Java / JVM
docs.oracle.com
openjdk.org
kotlinlang.org

# Other Languages
julialang.org
ruby-lang.org
elixir-lang.org
haskell.org
scala-lang.org

# General
devdocs.io

---

## 2. Databases & Storage

# PostgreSQL
postgresql.org
wiki.postgresql.org
pganalyze.com/blog
use-the-index-luke.com
explain.dalibo.com
pgvector.github.io

# MySQL / MariaDB
dev.mysql.com
mariadb.com/kb

# SQLite
sqlite.org
phiresky.github.io  # sqlite in the browser / wasm work

# NoSQL
docs.mongodb.com
redis.io
redis.com/blog
docs.couchdb.org
cassandra.apache.org

# NewSQL / Distributed
cockroachlabs.com/blog
planetscale.com/blog
vitess.io

# Columnar / OLAP
clickhouse.com/docs
duckdb.org
docs.databricks.com/en/delta

# Time-series
docs.influxdata.com
prometheus.io/docs
victoriametrics.com/blog

# Vector Databases
weaviate.io/developers
qdrant.tech/documentation
milvus.io/docs
docs.trychroma.com
pgvector.github.io

# Search
www.elastic.co/docs
opensearch.org/docs
solr.apache.org

---

## 3. Big Data & Data Engineering

# Batch Processing
spark.apache.org
hadoop.apache.org
hive.apache.org

# Stream Processing
kafka.apache.org
flink.apache.org
beam.apache.org
docs.confluent.io

# Orchestration
airflow.apache.org
docs.prefect.io
dagster.io/docs
luigi.readthedocs.io

# Analytics Engineering
docs.getdbt.com
docs.snowflake.com
www.databricks.com/blog

# Query Engines
trino.io
prestodb.io
duckdb.org

# Data Formats
parquet.apache.org
arrow.apache.org
avro.apache.org
delta.io

# Visualization & BI
grafana.com/docs
superset.apache.org

---

## 4. AI / ML Frameworks & Libraries

# Deep Learning Frameworks
pytorch.org
tensorflow.org
jax.readthedocs.io
flax.readthedocs.io
keras.io

# Scikit-learn & Classical ML
scikit-learn.org
xgboost.readthedocs.io
lightgbm.readthedocs.io
catboost.ai

# NLP & LLM Tooling
huggingface.co
docs.vllm.ai
blog.vllm.ai
lm-sys.org
ollama.com
text-generation-webui.readthedocs.io
github.com/ggerganov/llama.cpp

# RAG & Agents
docs.llamaindex.ai
docs.langchain.com
python.langchain.com
docs.crewai.com
smith.langchain.com

# Model Evaluation
paperswithcode.com
huggingface.co/spaces/open-llm-leaderboard
lmsys.org/blog  # Chatbot Arena

# Data Processing
numpy.org/doc
pandas.pydata.org
docs.pola.rs
xarray.pydata.org
scipy.org

# Visualization
matplotlib.org
plotly.com/python
seaborn.pydata.org
bokeh.org

---

## 5. GPU, CUDA & Inference Optimization

docs.nvidia.com
developer.nvidia.com
developer.nvidia.com/blog
forums.developer.nvidia.com
github.com/NVIDIA/TensorRT
github.com/NVIDIA/cutlass
github.com/NVIDIA/nccl
docs.nvidia.com/deeplearning/tensorrt
pytorch.org/docs/stable/cuda.html
triton-lang.org
github.com/openai/triton
amd.com/en/developer/rocm
rocm.docs.amd.com

---

## 6. DevOps, Infrastructure & Systems

# Containers & Orchestration
docs.docker.com
kubernetes.io/docs
helm.sh/docs
docs.podman.io

# Infrastructure as Code
developer.hashicorp.com
www.terraform.io/docs
docs.ansible.com
www.packer.io/docs

# CI/CD
docs.github.com/en/actions
docs.gitlab.com
circleci.com/docs
www.jenkins.io/doc

# Service Mesh & Networking
istio.io/latest/docs
linkerd.io/docs
envoyproxy.io/docs

# Observability
grafana.com/docs
prometheus.io/docs
opentelemetry.io/docs
jaegertracing.io/docs
www.elastic.co/observability

# Linux & Systems
man7.org
kernel.org
tldp.org
lwn.net
www.freedesktop.org
pubs.opengroup.org  # POSIX

---

## 7. Cloud Platforms

aws.amazon.com/documentation
docs.aws.amazon.com
cloud.google.com/docs
learn.microsoft.com/en-us/azure
docs.digitalocean.com
docs.hetzner.com
www.cloudflare.com/developer-platform

---

## 8. Web Development

# Standards
developer.mozilla.org
html.spec.whatwg.org
www.w3.org
tc39.es
fetch.spec.whatwg.org

# Frameworks
nextjs.org/docs
react.dev
vuejs.org
svelte.dev/docs
docs.astro.build
fastapi.tiangolo.com
flask.palletsprojects.com
docs.djangoproject.com

# APIs & Protocols
grpc.io
graphql.org
openapis.org
json-schema.org
protobuf.dev

---

## 9. Security

owasp.org
cve.mitre.org
cwe.mitre.org
nvd.nist.gov
portswigger.net/web-security
cryptography.io
doc.libsodium.org
www.rfc-editor.org  # RFCs

---

## 10. MCP & Agentic Development

# MCP Protocol
spec.modelcontextprotocol.io
modelcontextprotocol.io
gofastmcp.com

# Claude Code / Anthropic
docs.anthropic.com
anthropic.com/research

# OpenCode
opencode.ai/docs
github.com/sst/opencode

# Agent Frameworks
langchain.com/langgraph
autogen.readthedocs.io
microsoft.github.io/autogen
smolagents.huggingface.co

---

## 11. Academic & Research

# Preprint Servers
arxiv.org
biorxiv.org

# Conference Proceedings
papers.nips.cc       # NeurIPS
proceedings.mlr.press # ICML, AISTATS, COLT
openreview.net        # ICLR and others
aclanthology.org      # NLP / ACL
proceedings.neurips.cc

# Digital Libraries
dl.acm.org
ieeexplore.ieee.org
dblp.org
semanticscholar.org
scholar.google.com

# Journals
jmlr.org
www.jair.org

# University Research Labs
bair.berkeley.edu/blog
ai.stanford.edu
csail.mit.edu
mlsys.org

---

## 12. High-Signal Engineering Blogs

# Distributed Systems & Databases
martin.kleppmann.com       # Martin Kleppmann — DDIA author
brooker.co.za/blog         # Marc Brooker — AWS distributed systems
muratbuffalo.blogspot.com  # Murat — distributed systems papers
aphyr.com                  # Kyle Kingsbury — Jepsen, correctness
blog.acolyer.org           # The Morning Paper — CS paper summaries
highscalability.com        # Architecture case studies
brandur.org                # Brandur Leach — Postgres, APIs

# Systems & Debugging
jvns.ca                    # Julia Evans — debugging, Linux, networking
rachelbythebay.com         # Rachel — systems war stories
matklad.github.io          # matklad — Rust, compilers, IDEs
danluu.com                 # Dan Luu — systems, benchmarks, hardware
research.swtch.com         # Russ Cox — Go, algorithms

# AI/ML Practitioners
simonwillison.net          # Simon Willison — LLMs, tools, security
karpathy.ai                # Andrej Karpathy — deep learning
colah.github.io            # Chris Olah — interpretability
lilianweng.github.io       # Lilian Weng — RL, LLMs, deep dives
sebastianraschka.com       # Sebastian Raschka — LLMs, ML education
eugeneyan.com              # Eugene Yan — applied ML, RecSys

# General Deep Technical
blog.cloudflare.com        # Cloudflare — networking, security, performance
netflixtechblog.com        # Netflix — scale, streaming, ML
engineering.atspotify.com  # Spotify — audio ML, data, personalization
stripe.com/blog            # Stripe — payments, reliability, APIs
slack.engineering          # Slack — messaging, performance
engineering.fb.com         # Meta — scale, infrastructure
uber.com/en/blog/engineering # Uber — maps, distributed systems
dropbox.tech               # Dropbox — storage, sync, Rust migration
github.blog                # GitHub — Git, DevEx, LLMs
linkedin.engineering        # LinkedIn — Kafka origins, data infra
instagram-engineering.com  # Instagram — scale, Python, Django

---

## 13. Community & Q&A

stackoverflow.com
superuser.com
serverfault.com
unix.stackexchange.com
dba.stackexchange.com
datascience.stackexchange.com
discuss.python.org
discuss.pytorch.org
github.com  # issues and discussions — append /org/repo/issues

# News & Aggregators (high signal, not SEO farms)
news.ycombinator.com   # Hacker News — filter to technical discussions
lobste.rs              # Lobsters — curated tech links
reddit.com/r/MachineLearning
reddit.com/r/rust
reddit.com/r/golang
reddit.com/r/postgresql

---

## 14. Reference & Standards

# Language Specs
ecma-international.org   # ECMAScript / JavaScript spec
tc39.es                  # TC39 proposals
ietf.org                 # Internet standards
www.rfc-editor.org       # RFCs

# Software Design
12factor.net
martinfowler.com
www.infoq.com

# Books (online)
missing.csail.mit.edu    # The Missing Semester
craftinginterpreters.com # Crafting Interpreters (free online)
dataintensive.net        # DDIA companion
learncpp.com

---

## 15. Hardware (relevant to GPU servers)

# NVIDIA
docs.nvidia.com
developer.nvidia.com
forums.developer.nvidia.com
github.com/NVIDIA

# PCIe / Motherboard
pcisig.com
supermicro.com/manuals
ark.intel.com

# Power & Thermals
corsair.com/documentation
www.techpowerup.com  # GPU specs, power readings

## 16. General Knowledge — Reference Sources

# Encyclopedias
en.wikipedia.org
www.britannica.com
encyclopedia.com

# Government / International Organizations
www.un.org
europa.eu
ec.europa.eu
worldbank.org
imf.org
who.int
unesco.org

# News / Analysis (established outlets)
www.bbc.co.uk/news
www.nytimes.com
www.theguardian.com
apnews.com
reuters.com
www.ft.com

# Maps / Geography
www.worldatlas.com
maps.google.com

---

## Excluded (intentionally)
# Do NOT add these — SEO farms, marketing sites, or too low signal:
# medium.com (exceptions: specific publications like towardsdatascience.com)
# towards*.com clones
# analyticsvidhya.com (volume over depth)
# kdnuggets.com (aggregator, low original content)
# geeksforgeeks.org (often incorrect, SEO-optimized)
# javatpoint.com (same)
# tutorialspoint.com (same)
# w3schools.com (beginner-only, often outdated)
# facebook.com (social media, no editorial standards)
# www.facebook.com
# instagram.com (image-only, no substantive content)
# tiktok.com (short-form video, no research value)
# pinterest.com (image aggregation, no original content)
# tumblr.com (blog platform, low signal-to-noise)
# quora.com (crowdsourced Q&A, often incorrect or opinionated)
