## Executive summary

Your idea occupies a credible gap, but “learn Bash through a browser game” is already a crowded proposition. The stronger differentiation is:

> A teacher-run introductory shell course for ages 13–14 that diagnoses mastery separately by command-line domain and cognitive operation, then selects the next hands-on task accordingly.

I found no verified product combining that entire specification. That is a finding about the products and public documentation reviewed—not proof that no such product exists.

The most important competitive conclusions are:

- **BashQuest** is the closest browser-game competitor: a simulated filesystem, typed commands, immediate validation, quests, XP, and a curriculum spanning your intended scope. Its public interface shows 150 quests across 17 chapters, but I found no documented per-skill adaptive model or classroom dashboard.[[bashquest](https://www.bashquest.com/)]
- GameShell is the closest teaching-oriented foundation: it was explicitly created for university students and high schoolers, uses a real Bash session, checks missions, supports customized classroom distributions, and is GPLv3. It is not a ready-made adaptive browser classroom product.[[github](https://github.com/phyver/GameShell)][[github](https://github.com/phyver/GameShell/blob/master/doc/gameshell.md)]
- **picoCTF** is the strongest existing alternative when classroom operations matter: a real browser-accessible Linux shell, student-progress tracking, teacher batch registration, and an explicitly 13+ audience. Its subject is cybersecurity rather than a systematic beginner Bash course.[[picoctf](https://picoctf.org/get_started.html)][[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)]
- Terminal rendering, real browser-side Linux execution, managed Linux sandboxes, and probabilistic skill tracking are separately available. Your defensible work is the assessment design, task bank, mastery interpretation, and teacher workflow—not a terminal emulator.[[npmjs](https://www.npmjs.com/package/@xterm/xterm)][[github](https://github.com/copy/v86)][[github](https://github.com/e2b-dev/infra)][[github](https://github.com/CAHLR/pyBKT)]

Research date: November 26, 2026. Prices below are USD unless stated otherwise.

## 1. Scope and interpretation

I searched official sites, documentation, GitHub, Product Hunt, Hacker News, Reddit, G2, and Capterra. Primary sources determine the feature and licensing findings; community and review sites provide supporting evidence, not proof of learning effectiveness.

Notation:

- `?` means unverified, uncertain, or an inference requiring validation.
- “Active” means an operating service or a project presenting ongoing development—not a guarantee of support or school readiness.
- “Dormant?” means a legacy resource whose current maintenance could not be established.
- “No documented model” is not the same as proving no internal adaptation exists.
- A terminal that displays realistic output is not necessarily real Bash. I distinguish command simulation, actual shell binaries, and terminal UI components.

For comparison, “true per-skill model” means a persistent learner state for individual skills that influences instruction. A fixed sequence, unlocking levels, an AI chatbot, or a visual skill tree does not by itself meet that definition.

## 2. Categorized landscape

### A. Interactive command-line learning and terminal games

|Product and URL|Description and target audience|Price/free tier|Maturity|
|---|---|---|---|
|[BashQuest](https://www.bashquest.com/)|Browser-based simulated Linux terminal with quests, XP, and boss challenges; beginner/self-directed audience, with later DevOps-oriented scenarios. Strong overlap with navigation, files, filtering, pipes, and redirection.|Free, according to official description.|Active site; maintenance cadence ? [[bashquest](https://www.bashquest.com/)]|
|[WebTerm](https://webterm.app/)|Browser-side simulated shell with mission validation against filesystem/repository state; begins with keyboard and terminal basics and extends to Git and Vim. Explicitly targets beginners and engineers.|Free; no account required.|Active; site reports v1.16.0, updated October 8, 2026. [[webterm](https://webterm.app/)]|
|[Linux Survival](https://linuxsurvival.com/)|Introductory Linux tutorial with a simulated terminal; approachable starting point for complete beginners.|Free.|Available; maintenance status dormant? [[linuxsurvival](https://linuxsurvival.com/)]|
|[GameShell](https://github.com/phyver/GameShell)|Mission-based learning in a real Bash session, designed for university students and high schoolers; customizable for teaching.|Free software; hosting/deployment extra.|Active project according to README; exact latest release date ? [[github](https://github.com/phyver/GameShell)]|
|[Terminus](https://web.mit.edu/mprat/Public/web/Terminus/Web/main.html)|MIT student text-adventure project that teaches shell-like commands through exploration and quests; a simulated game world rather than a complete Unix environment.|Historical public game; current availability ?|Dormant? Original report dated May 12, 2011; live game could not be verified. [[web.mit](http://web.mit.edu/mprat/Public/web/Terminus/Java/CMS.590Game2FinalReport.pdf)]|
|[Codecademy: Learn the Command Line](https://www.codecademy.com/learn/learn-the-command-line)|Guided hands-on beginner course covering navigation, filesystem manipulation, redirection, and environment configuration; career/self-study positioning.|Free introductory/related lessons; additional projects, assessments, and certificates tied to paid plans. Exact current subscription price ?|Active. [[codecademy](https://www.codecademy.com/learn/learn-the-command-line)]|
|[OverTheWire: Bandit](https://overthewire.org/wargames/bandit/)|Sequential shell puzzles on real remote systems, explicitly for absolute beginners; progression uses credentials found in each level. Normally accessed over SSH, not a native browser learning interface.|Publicly accessible; subscription charge not identified.|Active public service. [[overthewire](https://overthewire.org/wargames/bandit/)][[overthewire](https://overthewire.org/wargames/bandit/bandit0.html?ref=jeremy-perreau)][[overthewire](https://overthewire.org/wargames/bandit/bandit1.html)]|

Important overlap: WebTerm already checks actual simulated-environment state rather than merely matching a multiple-choice response. BashQuest already includes multi-command “repair the broken project” scenarios. Neither mechanic alone differentiates your product.[[bashquest](https://www.bashquest.com/)][[webterm](https://webterm.app/)]

### B. CLI assessment, practice, and certification preparation

|Product and URL|Description and target audience|Price/free tier|Maturity|
|---|---|---|---|
|[CMD Challenge](https://cmdchallenge.com/)|Browser-based one-line shell challenges; useful as a practice/assessment reference rather than a classroom course. Audience: learners with some command-line knowledge.|Free public challenges; commercial terms ?|Live; maintenance cadence ? Execution architecture was not independently verified. [[cmdchallenge](https://cmdchallenge.com/)][[guides.temple](https://guides.temple.edu/c.php?g=995754&p=7424146)]|
|[KodeKloud](https://kodekloud.com/)|Browser-based real-system Linux courses, hands-on labs, task practice, and certification-oriented challenges; aimed at adult IT/DevOps learners.|Selected courses/labs free. Business page advertises from $25/user/month; current individual plan amounts did not render reliably.|Active commercial platform. [[kodekloud](https://kodekloud.com/close-your-devops-gap)][[support.kodekloud](https://support.kodekloud.com/what-does-free-plan-offers)][[kodekloud](https://kodekloud.com/courses/linux-challenges)][[kodekloud](https://kodekloud.com/courses/the-linux-basics-course)]|
|[LabEx](https://labex.io/)|Browser-accessible practical environments, Linux skill trees, projects, challenge solutions, and AI assistance; aimed mainly at technical self-study and teams.|Free tier: 3 VMs/day. Pro: $99.90/year. Team management free up to 100 members; paid Pro seats optional.|Active commercial platform. [[labex](https://labex.io/pricing)][[labex](https://labex.io/)][[labex](https://labex.io/teams)]|
|[Killercoda](https://killercoda.com/)|Browser-based Linux/Kubernetes practice environments and author-created scenarios; relevant both as practice and as a hosted delivery platform. Audience: technical learners and scenario authors.|Free public scenarios; free sessions normally limited to 1 hour. Paid PLUS extends sessions to 4 hours. Exact paid price ?|Active. [[killercoda](https://killercoda.com/pricing)][[killercoda](https://killercoda.com/faq)][[sefism](https://www.sefism.com/resources/killercoda/)]|
|[Katacoda / O’Reilly](https://www.oreilly.com/online-learning/leveraging-katacoda-technology.html)|Historical browser-lab platform for technical learning; useful as a dependency-risk case, not a current free platform to build on.|Public Katacoda service unavailable; technology moved into paid O’Reilly offerings.|Acquired November 19, 2019; public site closed June 15, 2022. [[oreilly](https://www.oreilly.com/content/oreilly-acquires-katacoda-and-a-new-way-for-2-5m-customers-to-learn/)][[oreilly](https://www.oreilly.com/online-learning/leveraging-katacoda-technology.html)]|

LabEx deserves particular attention: unlike a bare tutorial, it already offers team dashboards and member/group management. However, its documented “skill trees” do not establish a probabilistic per-skill learner model or domain × cognitive-operation adaptation.[[labex](https://labex.io/)][[labex](https://labex.io/teams)]

### C. Adaptive platforms and engines worth studying

These are not Bash competitors. They are included because their instructional mechanisms are technically relevant.

|Product and URL|How adaptation actually works|Audience, pricing, maturity|
|---|---|---|
|[ALEKS](https://www.aleks.com/)|Knowledge Space Theory models feasible combinations of mastered topics. Adaptive assessment estimates a learner’s knowledge state; instruction offers topics the learner is ready to learn, with subsequent knowledge checks. This is not just “harder question after a correct answer.”|School and higher-education math/science. Individual subscription $19.95/month or $179.95/year; school pricing separate ?. Active, proprietary. [[aleks](https://www.aleks.com/about_aleks/knowledge_space_theory)][[aleks](https://www.aleks.com/about_aleks)][[aleks](https://www.aleks.com/buy_aleks_now)]|
|[MATHia](https://www.carnegielearning.com/solutions/math/mathia)|Tracks skill proficiency and responds to problem-solving actions, strategies, and mistakes with targeted practice/hints. Official reporting defines proficiency as a 95% probability of understanding a skill. Exact current inference algorithm is not disclosed in the reviewed documentation ?.|Grades 6–12; teacher and school reporting. Quote-based pricing; numeric school cost ?. Active, proprietary. [[carnegielearning](https://www.carnegielearning.com/solutions/math/mathia)][[support.carnegielearning](https://support.carnegielearning.com/help-center/math/teaching-strategies/educators/mathia/mathia-reports/skills-reports/article/skill-reports-group-view/)][[carnegielearning](https://www.carnegielearning.com/hubfs/PDFs/Marketing%20Collateral%20PDFs/Product%20Overview%20Brochures/2026-MATHia-Overview-Brochure.pdf?hsLang=en)][[carnegielearning](https://www.carnegielearning.com/solutions/math/mathia/demo/)]|
|[pyBKT](https://github.com/CAHLR/pyBKT)|Reusable Bayesian Knowledge Tracing library—not a finished learning platform. Estimates latent mastery from response sequences, including learning, guessing, slipping, and optional forgetting. Its roster interface maintains per-student/per-skill mastery states. You must supply skill tagging, task selection, and the teaching UI.|Researchers and developers. Free, MIT-licensed; local/self-hosted operation. Active development evidence in 2026. [[github](https://github.com/CAHLR/pyBKT)][[github](https://github.com/CAHLR/pyBKT/pulls)]|

What is instructive for your model:

- ALEKS demonstrates prerequisite-aware selection among feasible next topics.
- MATHia demonstrates that “how the learner solved it” can matter more than the final answer alone.
- pyBKT provides a practical baseline implementation for mastery estimation without purchasing a proprietary math platform.[[github](https://github.com/CAHLR/pyBKT)][[aleks](https://www.aleks.com/about_aleks/knowledge_space_theory)][[carnegielearning](https://www.carnegielearning.com/hubfs/PDFs/Marketing%20Collateral%20PDFs/Product%20Overview%20Brochures/2026-MATHia-Overview-Brochure.pdf?hsLang=en)]

None of these sources establishes that “navigation × debugging” is automatically a valid independent skill. Treat your proposed skill decomposition as a hypothesis to validate with learner data, rather than an already-proven taxonomy.

### D. Embeddable terminals and sandbox infrastructure

|Component and URL|What you actually get / intended user|Cost, licensing, maturity|
|---|---|---|
|[xterm.js](https://xtermjs.org/)|Browser terminal frontend: rendering, keyboard input, terminal interaction. It does not provide Bash, Linux commands, or a filesystem by itself. For application developers.|Free, MIT. Active; GitHub shows November 2026 updates. [[github](https://github.com/orgs/xtermjs/repositories)][[npmjs](https://www.npmjs.com/package/@xterm/xterm)]|
|[v86](https://github.com/copy/v86)|Browser-side x86 hardware emulation with WebAssembly JIT; can run an actual Linux guest and real shell binaries. Embeddable API, serial terminal integration, filesystem access, and save/restore examples.|Free, BSD-2-Clause core, with separately licensed dependencies and guest images. Active. Current implementation does not support 64-bit guest kernels. [[github](https://github.com/copy/v86)]|
|[CheerpX](https://cheerpx.io/licensing)|Browser execution of unmodified x86 binaries; relevant for shipping real command-line tools without a server per learner. For application developers and institutions.|Proprietary. Community license covers specified individual/FOSS/evaluation uses; organizational, redistribution, and self-hosting cases require licensing review. Academic discounts/free or heavily discounted classroom licenses may be available. Active. [[cheerpx](https://cheerpx.io/docs/licensing)][[labs.leaningtech](https://labs.leaningtech.com/blog/cx-10)][[cheerpx](https://cheerpx.io/licensing)]|
|[Wasmer SDK / wasmer.sh](https://github.com/wasmerio/wasmer-sdk)|WebAssembly/WASIX sandbox SDK with filesystem, processes, streams, and browser-shell examples. Runs compatible packages, not an arbitrary full Linux installation.|SDK MIT; package licenses separate. Active, but current SDK explicitly labeled alpha. [[github](https://github.com/wasmerio/wasmer-sdk)][[npmjs](https://www.npmjs.com/package/@wasmer/sdk)]|
|[WebContainers](https://webcontainers.io/)|In-browser Node.js runtime with filesystem and a custom `jsh` shell. Strong for web-development tutorials; not evidence of full Bash/GNU compatibility.|Free for open-source uses; commercial for-profit production requires a license; prototypes/POCs exempt. Active proprietary runtime. [[webcontainers](https://webcontainers.io/tutorial/7-add-interactivity)][[webcontainers](https://webcontainers.io/enterprise)][[webcontainers](https://webcontainers.io/guides/introduction)]|
|[E2B](https://e2b.dev/)|API-managed isolated Linux microVMs with processes, PTYs, filesystem operations, templates, and network controls. Buy managed hosting or operate the open-source runtime.|Runtime Apache-2.0. Cloud Hobby: $100 one-time credit, 10 concurrent sandboxes; Pro: $150/month plus usage, 100 concurrent. Active. [[e2b](https://e2b.dev/pricing)][[github](https://github.com/e2b-dev/infra)]|

Do not confuse these layers:

```
Terminal UI       Shell/runtime          Instruction
xterm.js     +    Bash in sandbox    +    tasks, grading, mastery, reporting
```

A production runtime does not supply the learning system, and a realistic-looking terminal does not establish Bash compatibility.[[npmjs](https://www.npmjs.com/package/@xterm/xterm)][[github](https://github.com/e2b-dev/infra)][[webcontainers](https://webcontainers.io/tutorial/7-add-interactivity)]

### E. Classroom-oriented products and coding games

|Product and URL|Why it belongs here / audience|Price and maturity|
|---|---|---|
|[picoCTF / picoGym](https://picoctf.org/)|Cybersecurity puzzles with a real Linux webshell, introductory shell on-ramps, classroom scoreboards, and teacher progress monitoring. Explicit middle/high-school audience, 13+. Strongest classroom-plus-shell reference.|Free. Active; open-source project, although a complete current self-hosting path/license audit was not verified ?. [[picoctf](https://picoctf.org/)][[picoctf](https://picoctf.org/get_started.html)][[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)][[picoctf](https://picoctf.org/about.html)]|
|[CodeCombat](https://codecombat.com/)|Typed Python/JavaScript coding game with school workflows and teacher tools; no Bash terminal. Included only as a close classroom-game delivery reference—not as evidence of a technically documented adaptive mastery engine.|Classroom license via sales; exact current per-student price ?. Historical official guidance describes a free introductory classroom course. Active. [[codecombat](https://codecombat.com/about)][[discourse.codecombat](https://discourse.codecombat.com/t/still-very-confused-about-what-needs-to-be-paid-for/8728)]|

CodeCombat is the deliberate non-CLI exception: it illustrates the school product wrapper—student accounts, password management, teacher guides, and progress tracking—that a terminal tutorial lacks. Its game engine is not equivalent to a reusable Bash course.[[discourse.codecombat](https://discourse.codecombat.com/t/still-very-confused-about-what-needs-to-be-paid-for/8728)][[github](https://github.com/codecombat/codecombat)]

## 3. Comparison against your differentiators

“None documented” below means the reviewed public evidence did not establish adaptive task selection. Cost is per learner unless labeled as infrastructure.

|Product|Hands-on terminal|Adaptivity|Assessment / teacher reporting|K–12 suitability and safety|Open source / self-host / offline|Approximate cost|
|---|---|---|---|---|---|---|
|BashQuest|Simulated|None documented; ordered quests/unlocks|Instant validation; teacher dashboard ?|Beginner-friendly presentation; school controls/age terms ?|License, self-host, offline ?|$0 [[bashquest](https://www.bashquest.com/)]|
|WebTerm|Simulated browser filesystem|None documented; mission sequence|Environment-state checks; teacher reporting ?|No signup; mistakes confined to virtual filesystem; desktop keyboard recommended|Source/license and supported offline use ?|$0 [[webterm](https://webterm.app/)]|
|Linux Survival|Simulated|None documented|Tutorial practice; teacher reports ?|Simple beginner entry; classroom administration ?|Source/self-host/offline ?|$0 [[linuxsurvival](https://linuxsurvival.com/)]|
|GameShell|Real Bash|None documented; configurable mission sequence|Mission checks; customizable student archives, not verified live dashboard|Explicit high-school use; local real shell needs a sandbox|GPLv3 / yes / yes after setup|$0 software + deployment [[github](https://github.com/phyver/GameShell)][[github](https://github.com/phyver/GameShell/blob/master/doc/gameshell.md)]|
|Terminus|Simulated game commands|Scripted quest progression|Game progress; reporting ?|Historically beginner-oriented; current operability ?|License/self-host/offline ?|Historical free access; current ? [[web.mit](http://web.mit.edu/mprat/Public/web/Terminus/Java/CMS.590Game2FinalReport.pdf)]|
|Codecademy|Hands-on terminal; backend implementation ?|Per-skill command-line model ?; AI help is not proof|Autograding/quizzes; school-specific dashboard ?|Beginner course; career-oriented, school approvals ?|Proprietary service; offline/self-host not verified|Free lessons; paid extras ? [[codecademy](https://www.codecademy.com/learn/learn-the-command-line)]|
|Bandit|Real remote shell via SSH|None; sequential levels|Password-based level completion; teacher reporting ?|Beginner starting point, later security topics; SSH/network access required|Public hosting; reusable deployment/license ?|No paid subscription identified [[overthewire](https://overthewire.org/wargames/bandit/)][[overthewire](https://overthewire.org/wargames/bandit/bandit0.html?ref=jeremy-perreau)][[overthewire](https://overthewire.org/wargames/bandit/bandit17.html)]|
|CMD Challenge|Typed shell tasks; execution backend ?|None documented|Task success/failure; classroom reports ?|More practice-oriented; beginner scaffolding limited ?|Source/deployment/license need verification|$0 public access [[cmdchallenge](https://cmdchallenge.com/)][[guides.temple](https://guides.temple.edu/c.php?g=995754&p=7424146)]|
|KodeKloud|Real browser labs|AI assistance/skill assessment; true per-skill model ?|Lab checks; business progress reporting|Adult IT focus; minor terms and school controls ?|Proprietary service|Free selected labs; business from $25/month [[kodekloud](https://kodekloud.com/close-your-devops-gap)][[support.kodekloud](https://support.kodekloud.com/what-does-free-plan-offers)][[legacy.kodekloud](https://legacy.kodekloud.com/pricing-legacy/)][[kodekloud](https://kodekloud.com/courses/the-linux-basics-course)][[kodekloud](https://kodekloud.com/business/ai)]|
|LabEx|Real browser-accessible environments|Skill trees and AI support; true mastery model ?|Team dashboard and group/member management; operation-level mastery ?|Can organize classmates; K–12-specific privacy/features ?|Service not established as self-hostable; Linux Journey content separately open|$0 limited / $99.90 yearly Pro [[labex](https://labex.io/pricing)][[labex](https://labex.io/)][[labex](https://labex.io/teams)]|
|Killercoda|Real remote Linux scenarios|None documented; authored steps|Scenario progress; class analytics ?|Useful authoring route; child accounts/privacy and classroom controls ?|Public scenario authoring; platform self-host/offline ?|$0 public scenarios; paid extensions ? [[killercoda](https://killercoda.com/pricing)][[killercoda](https://killercoda.com/faq)][[sefism](https://www.sefism.com/resources/killercoda/)]|
|picoCTF|Real Linux webshell|Curated challenges/playlists, not documented per-skill model|Classroom tracking, timestamps, scoreboards|Explicitly 13+; teacher batch accounts; cybersecurity content requires curation|Open-source project; current full self-host/offline path ?|$0 [[picoctf](https://picoctf.org/get_started.html)][[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)][[picoctf](https://picoctf.org/resources.html)][[picoctf](https://picoctf.org/about.html)]|
|ALEKS|None|True topic-level knowledge-state model|School learning platform; exact report fit for your schema ?|Established K–12 subject use; not CLI|Proprietary / no reusable engine established|$19.95 monthly individual; school quote ? [[aleks](https://www.aleks.com/about_aleks)][[mheducation](https://www.mheducation.com/prek-12/program/aleks/MKTSP-GAB02M0.html)][[aleks](https://www.aleks.com/buy_aleks_now)]|
|MATHia|None|True skill-level proficiency model; action-sensitive support|Detailed skill reports and live classroom insights|Grades 6–12; not CLI|Proprietary / no reusable engine established|School quote ? [[carnegielearning](https://www.carnegielearning.com/solutions/math/mathia)][[support.carnegielearning](https://support.carnegielearning.com/help-center/math/teaching-strategies/educators/mathia/mathia-reports/skills-reports/article/skill-reports-group-view/)][[carnegielearning](https://www.carnegielearning.com/solutions/math/mathia/demo/)]|
|CodeCombat|None; typed programming code|Per-skill adaptive model not verified|Classroom dashboard and teacher resources|School-oriented; fantasy-game content|MIT engine/CC-BY assets, but levels not open; self-hosting is not full course reuse|School quote ? [[discourse.codecombat](https://discourse.codecombat.com/t/still-very-confused-about-what-needs-to-be-paid-for/8728)][[github](https://github.com/codecombat/codecombat)]|

Infrastructure comparison:

|Component|Terminal fidelity|Adaptivity/reporting included|School deployment implications|Open source / self-host / offline|Per-student cost basis|
|---|---|---|---|---|---|
|xterm.js|UI only; backend determines semantics|None|You implement execution restrictions and accounts|MIT / yes / frontend can be bundled locally|$0 license [[npmjs](https://www.npmjs.com/package/@xterm/xterm)]|
|v86 + chosen Linux image|Real guest Bash if installed|None|Browser-contained guest; benchmark school hardware|BSD core / yes / possible with locally served assets|$0 runtime license; distribution/support extra [[github](https://github.com/copy/v86)]|
|CheerpX|Real compatible Linux binaries|None|Browser execution; institutional license needed for applicable uses|Proprietary / self-host requires commercial license / offline terms ?|Quote or qualifying community use [[cheerpx](https://cheerpx.io/docs/licensing)][[labs.leaningtech](https://labs.leaningtech.com/blog/cx-10)]|
|Wasmer SDK|Real WASM/WASIX programs; Bash fidelity must be tested ?|None|Browser headers/runtime requirements; alpha maturity|MIT SDK / yes / offline packaging needs testing ?|$0 SDK license [[github](https://github.com/wasmerio/wasmer-sdk)][[npmjs](https://www.npmjs.com/package/@wasmer/sdk)]|
|WebContainers|Custom shell, not general Linux/Bash|None|Cross-origin isolation and managed-browser compatibility requirements|Proprietary runtime / self-host rights ? / offline ?|Commercial quote; qualifying free uses [[webcontainers](https://webcontainers.io/tutorial/7-add-interactivity)][[webcontainers](https://webcontainers.io/enterprise)][[webcontainers](https://webcontainers.io/guides/browser-support)][[webcontainers](https://webcontainers.io/guides/configuring-headers)]|
|E2B|Real Linux shell in microVM|No educational model|Network controls, concurrency, cloud processing, timeout configuration|Apache runtime / yes / local-network deployment possible; browser-only offline no|Metered runtime + plan; see below [[e2b](https://e2b.dev/pricing)][[github](https://github.com/e2b-dev/infra)]|

## 4. What is already well solved

### Browser command practice and gamification

Typed commands, virtual filesystems, mission checks, progressive unlocking, and XP already exist. BashQuest and WebTerm are the clearest evidence. A product differentiated only by “safe Bash practice with quests” will be difficult to distinguish from free alternatives.[[bashquest](https://www.bashquest.com/)][[webterm](https://webterm.app/)]

### Real-shell exercises and mission authoring

GameShell already provides a teaching-focused mission system in real Bash, saved progression, language variants, Docker instructions, and classroom customization. Use it as a benchmark or foundation before writing another mission runner.[[github](https://github.com/phyver/GameShell)][[github](https://github.com/phyver/GameShell/blob/master/doc/gameshell.md)]

### Disposable execution environments

You can reuse an emulator/runtime or buy remote Linux execution rather than constructing a sandbox platform from first principles. v86 and E2B are particularly relevant because they expose integration points beyond a visual terminal.[[github](https://github.com/copy/v86)][[github](https://github.com/e2b-dev/infra)]

### Basic probabilistic skill tracking

pyBKT already implements the core estimation machinery and a roster abstraction. What it does not provide is your Bash evidence model, task bank, scheduling policy, or classroom product.[[github](https://github.com/CAHLR/pyBKT)]

### Classroom progress tracking around technical puzzles

picoCTF already demonstrates webshell-based participation on Chromebooks, classroom tracking, and teacher-created accounts without student personal emails. Those are existing expectations, not novel features by themselves.[[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)]

## 5. Closest competitors and genuine gaps

### Closest direct competitor: BashQuest

My assessment: BashQuest is closest to the student-facing experience you describe because it combines browser delivery, a simulated shell, beginner explanations, immediate task validation, gamification, and your core command topics. It also includes debugging/recovery-style scenarios, not just command memorization.[[bashquest](https://www.bashquest.com/)]

Its documented weaknesses relative to your proposed product are:

- Per-skill adaptive task selection: not established.
- Domain × cognitive-operation mastery reporting: not established.
- Teacher assignment, roster, and classroom intervention workflow: not established.
- Explicit 13–14-year-old classroom design and school procurement/privacy support: not established.

These are documentation gaps, not verified claims that the features cannot exist.

GameShell is the closest alternative foundation when authentic shell behavior and teacher customization outweigh browser convenience. picoCTF is the closest alternative when ready-made classroom operations outweigh a narrowly focused Bash syllabus.[[github](https://github.com/phyver/GameShell)][[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)]

### Gaps your product could genuinely address

These are research-based product opportunities, not proven demand:

1. Domain × cognitive-operation assessment.  
    The reviewed terminal products do not document separately modeling “can execute navigation commands,” “can predict navigation results,” and “can debug navigation mistakes.” ALEKS and MATHia demonstrate finer-grained modeling in other subjects, not this shell taxonomy.[[bashquest](https://www.bashquest.com/)][[webterm](https://webterm.app/)][[aleks](https://www.aleks.com/about_aleks)][[support.carnegielearning](https://support.carnegielearning.com/help-center/math/teaching-strategies/educators/mathia/mathia-reports/skills-reports/article/skill-reports-group-view/)]
2. Diagnostic evidence from a command sequence.  
    A successful filesystem state does not reveal whether a student understood the path, copied a hint, or reached the result through trial and error. Your opportunity is to combine state checks with command history and task intent. MATHia’s action-sensitive approach is the relevant analogue.[[carnegielearning](https://www.carnegielearning.com/hubfs/PDFs/Marketing%20Collateral%20PDFs/Product%20Overview%20Brochures/2026-MATHia-Overview-Brochure.pdf?hsLang=en)]
3. A classroom-paced beginner course rather than an adult practice library.  
    Existing products tend toward self-study, professional labs, or cybersecurity puzzles. GameShell and picoCTF weaken any claim that “school shell teaching” is untouched, but neither documents your complete adaptive classroom combination.[[github](https://github.com/phyver/GameShell)][[picoctf](https://picoctf.org/get_started.html)][[kodekloud](https://kodekloud.com/courses/the-linux-basics-course)]
4. Teacher-visible explanations of adaptation.  
    A potentially useful report is: “Student navigates correctly but confuses current directory with command target; assign path-debugging practice.” This is a proposed feature—not something validated by the competitive search.
5. A predictable, school-controlled deployment package.  
    A browser-local runtime plus institution-controlled reporting could be attractive ?. Verify actual demand for offline operation, local hosting, and privacy controls with schools before making these expensive requirements.

## 6. What to reuse or buy

### Preferred technical shortlist

|Route|Reuse|Why it fits|Main tradeoff|
|---|---|---|---|
|Open-source, real browser Linux|v86 + custom Linux image containing Bash and required utilities|Actual shell semantics without a remote machine per student; embeddable filesystem and serial interfaces|Guest boot/download size, integration complexity, and performance on school hardware need testing. [[github](https://github.com/copy/v86)]|
|Managed real Linux|xterm.js + E2B|PTYs, filesystem APIs, snapshots/templates, and network controls already exist|Cloud cost, internet dependency, concurrent-class capacity, and school data review. [[npmjs](https://www.npmjs.com/package/@xterm/xterm)][[e2b](https://e2b.dev/pricing)][[github](https://github.com/e2b-dev/infra)]|
|Supported browser binary runtime|CheerpX|Run unmodified compatible binaries; potential academic licensing|Proprietary dependency; organizational/self-hosting terms require negotiation. [[cheerpx](https://cheerpx.io/docs/licensing)][[labs.leaningtech](https://labs.leaningtech.com/blog/cx-10)]|
|Existing teaching content/runner|GameShell inside an isolated runtime|Real-shell missions and classroom customization are already available|GPLv3 obligations; adaptation/reporting still yours. [[github](https://github.com/phyver/GameShell)][[github](https://github.com/phyver/GameShell/blob/master/doc/gameshell.md)]|
|Fast hosted instructional pilot|Custom Killercoda scenarios|Public scenario authoring avoids building the complete execution service|Not a verified white-label school platform; privacy, analytics, and integration terms ?. [[killercoda](https://killercoda.com/pricing)][[killercoda](https://killercoda.com/faq)]|
|Lightweight WASM experiment|Wasmer SDK|Open-source SDK with filesystem/process model|Alpha API and exact command/shell compatibility require a spike before commitment. [[github](https://github.com/wasmerio/wasmer-sdk)][[npmjs](https://www.npmjs.com/package/@wasmer/sdk)]|

I would not choose WebContainers simply because it has a terminal. Its documented shell is `jsh`, and its principal runtime is Node.js. Your curriculum needs Bash semantics, not merely a Unix-like prompt.[[webcontainers](https://webcontainers.io/tutorial/7-add-interactivity)][[webcontainers](https://webcontainers.io/guides/introduction)]

### Practical recommendation

For validation, compare two small prototypes:

- Browser-local: v86, a deliberately small Linux image, real Bash, and your own assessment adapter.
- Managed: xterm.js and E2B, using the same filesystem fixtures and task validators.

Test the same navigation, quoting, filtering, pipes, redirection, and simple-script exercises. Select based on fidelity, startup time, school-device performance, reset behavior, and operational burden—not terminal appearance. This is a proposed evaluation method grounded in the capabilities above.[[github](https://github.com/copy/v86)][[github](https://github.com/e2b-dev/infra)]

For adaptivity, prototype with pyBKT and a transparent rule-based scheduler before attempting a complex new learning model. Keep model-estimation code separate from the task-selection policy; pyBKT supplies the former, not a complete adaptive course.[[github](https://github.com/CAHLR/pyBKT)]

### Cost warning: classroom concurrency matters

E2B’s current official pricing lists 10 concurrent sandboxes on Hobby and 100 on Pro. A conventional class using one sandbox per student can therefore outgrow the free plan immediately, even if total runtime is low. Pro is $150/month before usage charges.[[e2b](https://e2b.dev/pricing)]

There is no meaningful universal “cost per student” for infrastructure: it depends on concurrent users, lesson duration, allocated CPU/RAM, idle shutdown, and how widely fixed fees are shared.

## 7. Licensing and school-use constraints

This is a licensing-risk checklist, not legal advice.

|Item|Constraint that matters|
|---|---|
|GameShell|GPLv3 permits use, but distributing modified versions or incorporating covered code requires a GPL compliance review. Do not treat “free for schools” as “can relicense into a closed product.” [[github](https://github.com/phyver/GameShell)]|
|xterm.js, pyBKT|MIT-licensed; retain applicable license/copyright notices. These are comparatively straightforward reuse candidates. [[npmjs](https://www.npmjs.com/package/@xterm/xterm)][[github](https://github.com/CAHLR/pyBKT)]|
|v86|Core is BSD-2-Clause; bundled dependencies and the Linux guest image have their own licenses. An emulator license does not license every OS image shown in its demos. [[github](https://github.com/copy/v86/blob/master/LICENSE)][[github](https://github.com/copy/v86)]|
|CheerpX|“Educational” does not automatically mean unrestricted free organizational use. Academic/public-sector organizations are directed to obtain a special quote; self-hosting requires a commercial license. [[cheerpx](https://cheerpx.io/docs/licensing)]|
|WebContainers|A commercial product sold to schools is still a commercial for-profit production use. The documented prototype exemption does not extend automatically to production. [[webcontainers](https://webcontainers.io/enterprise)]|
|Wasmer|MIT SDK does not remove separate licensing obligations for packages and binaries you distribute. Audit the actual curriculum runtime bundle. [[npmjs](https://www.npmjs.com/package/@wasmer/sdk)]|
|E2B|Runtime is Apache-2.0; managed service pricing/terms are separate. Cloud access is not a perpetual free deployment right. [[github](https://github.com/e2b-dev/infra)][[e2b](https://e2b.dev/pricing)]|
|CodeCombat|Code is MIT; art/music CC-BY; hosted levels explicitly are not open source. Self-hosting the engine does not give you the complete commercial curriculum. [[github](https://github.com/codecombat/codecombat)]|
|picoCTF|Users must be at least 13. Under-18 registration has consent requirements, with a teacher batch-registration alternative requiring appropriate authority and permissions. [[picoctf](https://picoctf.org/terms.html)]|
|Other hosted tutorials|Free access is not permission to copy exercises, embed the service commercially, or redistribute the simulator. Reuse rights for BashQuest, WebTerm, Linux Survival, and Terminus were not established ?.|

Separate software licensing from school approval: you still need to verify minor-account rules, data retention/deletion, subprocessors, hosting location, accessibility, and any required institutional agreements. The public feature pages reviewed do not establish those approvals for your deployment ?.

## 8. What discovery and review channels contributed

- Product Hunt surfaced WebTerm’s explicit positioning as an ephemeral, free, no-signup terminal-learning sandbox. This reinforces how commoditized “safe browser CLI practice” has become.[[producthunt](https://www.producthunt.com/products/webterm)]
- Hacker News has a substantial GameShell discussion dating to May 25, 2022. It supports developer/educator interest, not measured eighth-grade effectiveness.[[news.ycombinator](https://news.ycombinator.com/item?id=31502917)]
- Reddit contains a first-person GameShell teaching account describing the original university use and customization of mission order. This aligns with the repository’s official explanation.[[github](https://github.com/phyver/GameShell)][[reddit](https://www.reddit.com/r/bash/comments/uvwgfe/gameshell_a_fun_way_to_learn_or_teach_the_unix/)]
- Capterra reviews emphasize KodeKloud’s low-friction browser-based hands-on labs. G2 also lists KodeKloud’s professional DevOps training offering. Neither establishes suitability for 13–14-year-olds or a true per-skill adaptive engine.[[capterra](https://www.capterra.com/p/239528/Kodekloud/reviews/)][[g2](https://www.g2.com/sellers/kodekloud)]

I did not use aggregate review ratings as evidence of educational outcomes.

## 9. Confidence & gaps

High confidence:

- GameShell’s teaching origin, real Bash execution, customization, and GPLv3 licensing.
- WebTerm’s simulated browser filesystem, state-based mission validation, and no-signup model.
- picoCTF’s classroom features, webshell, and 13+ restrictions.
- v86’s real guest execution and lack of 64-bit guest support.
- The major licensing distinctions for xterm.js, CheerpX, WebContainers, CodeCombat, pyBKT, and E2B.[[github](https://github.com/phyver/GameShell)][[picoctf](https://picoctf.org/terms.html)][[picoctf](https://picoctf.org/research.html)][[github](https://github.com/copy/v86)][[github](https://github.com/e2b-dev/infra)][[github](https://github.com/CAHLR/pyBKT)][[webterm](https://webterm.app/)][[cheerpx](https://cheerpx.io/docs/licensing)][[webcontainers](https://webcontainers.io/enterprise)][[github](https://github.com/codecombat/codecombat)]

Unresolved:

- ? Whether any reviewed CLI vendor has an unpublished per-skill adaptive engine.
- ? Exact current paid prices for Codecademy, individual KodeKloud plans, Killercoda, CodeCombat classroom licenses, and institutional ALEKS/MATHia contracts.
- ? Current supported operation, license, and maintenance status of Terminus. One search result incorrectly characterized the historic URL as a typography tool; the original MIT report clearly identifies the command-line learning game, but the live page fetch failed.[[web.mit](http://web.mit.edu/mprat/Public/web/Terminus/Java/CMS.590Game2FinalReport.pdf)][[web.mit](https://web.mit.edu/mprat/Public/web/Terminus/Web/main.html)]
- ? Current maintenance status and reuse rights for Linux Survival.
- ? CMD Challenge’s current execution backend and verified deployment/license terms.
- ? Complete current picoCTF self-hosting feasibility and maintenance burden.
- ? Real Bash compatibility of a chosen Wasmer package set.
- ? Offline readiness, accessibility, and performance on your actual school devices.
- ? Willingness to pay. Competitive whitespace does not validate a school budget or purchasing route.

“Active” statuses are based on available service/project evidence, not hands-on operational testing.

## 10. Ten key source links

1. [BashQuest](https://www.bashquest.com/) — nearest browser-game overlap.[[bashquest](https://www.bashquest.com/)]
2. [WebTerm](https://webterm.app/) — simulated filesystem and state-based mission checks.[[webterm](https://webterm.app/)]
3. [GameShell repository](https://github.com/phyver/GameShell) — real Bash teaching engine and GPLv3.[[github](https://github.com/phyver/GameShell)]
4. [picoCTF getting started](https://picoctf.org/get_started.html) — classrooms and webshell delivery.[[picoctf](https://picoctf.org/get_started.html)]
5. [picoCTF terms](https://picoctf.org/terms.html) — age, consent, and teacher batch registration.[[picoctf](https://picoctf.org/terms.html)]
6. [ALEKS Knowledge Space Theory](https://www.aleks.com/about_aleks/knowledge_space_theory) — technically documented adaptive knowledge-state approach.[[aleks](https://www.aleks.com/about_aleks/knowledge_space_theory)]
7. [pyBKT repository](https://github.com/CAHLR/pyBKT) — reusable mastery-estimation engine.[[github](https://github.com/CAHLR/pyBKT)]
8. [v86 repository](https://github.com/copy/v86) — embeddable real browser-side Linux execution.[[github](https://github.com/copy/v86)]
9. [CheerpX licensing](https://cheerpx.io/docs/licensing) — school/organizational and self-hosting constraints.[[cheerpx](https://cheerpx.io/docs/licensing)]
10. [E2B runtime](https://github.com/e2b-dev/runtime) — reusable microVM execution, PTYs, filesystem APIs, and self-hosting.[[github](https://github.com/e2b-dev/infra)]

## Conclusion

Proceed with the idea as a differentiated instructional product, not as a novel terminal game.

The competitive evidence supports a narrower claim: existing tools cover shell practice, games, real execution, classroom tracking, and adaptive mastery separately; the reviewed products do not document your complete combination. The highest-value validation is whether operation-level diagnosis produces better teacher decisions and student transfer than a fixed-sequence browser course. Reuse the terminal/runtime layer, and concentrate your product effort on proving that difference.