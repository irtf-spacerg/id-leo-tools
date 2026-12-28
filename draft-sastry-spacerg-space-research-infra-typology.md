---
title: "A typology of Space Research Infrastructures"
abbrev: "SpaceRG-Infra"
category: info

docname: draft-sastry-spacerg-space-research-infra-typology-latest
submissiontype: IRTF
number:
date:
consensus: true
v: 3
area: IRTF
workgroup: "Systems and Protocol Aspects for Circumstellar Environments"
keyword:
 - simulators
 - emulators
 - testbeds
 - in-orbit platforms
 - datasets
 - measurement tools
 - implementations
 - libraries
 - visualizers
 - research platforms
venue:
  group: "Systems and Protocol Aspects for Circumstellar Environments"
  type: "Research Group"
  mail: "space@irtf.org"
  github: "irtf-spacerg/id-leo-tools"
  latest: "https://irtf-spacerg.github.io/id-leo-tools/draft-sastry-spacerg-space-research-infra-typology.html"

author:
 -
    fullname: Nishanth Sastry
    organization: University of Surrey
    email: n.sastry@surrey.ac.uk
 -
    fullname: Juan A. Fraire
    organization: Inria
    email: juan.fraire@inria.fr

normative:

informative:
  REGISTRY:
    title: SPACERG Space Networking Tools Registry
    target: https://irtf-spacerg.github.io/id-leo-tools/registry/
    author:
      org: IRTF Space Research Group
    date: false
  CONSTELLATIONS:
    title: SPACERG Satellite Constellation Registry
    target: https://irtf-spacerg.github.io/id-leo-constellations/registry/
    author:
      org: IRTF Space Research Group
    date: false
  DAGSTUHL:
    title: "Dagstuhl Seminar 26062: Connected Space: Challenges and Opportunities in Satellite Computing and Networking"
    target: https://www.dagstuhl.de/seminars/seminar-calendar/seminar-details/26062
    author:
      org: Schloss Dagstuhl, Leibniz Center for Informatics
    date: 2026-02

...

--- abstract

Space networking research increasingly relies on a heterogeneous ecosystem of software, datasets, experimental platforms, reference implementations, and operational research assets.
These resources have historically been developed independently by different research groups, agencies, and projects, making discovery, comparison, interoperability, and reuse difficult.
Existing registries typically catalog tools individually but provide limited guidance on their functional role within the research lifecycle.

This document proposes a typology for research infrastructures relevant to the Space Research Group (SPACERG).
The typology groups resources by the research function they serve, independently of their implementation technology or project origin.
The typology provides a common vocabulary for describing software and non-software research assets, supports the organization of community registries, and facilitates interoperability, reproducibility, and long-term maintenance of research infrastructures.
The typology is implemented by a machine-readable registry of research resources maintained by the research group.
The registry is updated continuously, while the typology is meant to remain stable.

--- middle

# Introduction

Research in space networking depends upon a broad collection of complementary research infrastructures.
These include simulation environments, network emulators, protocol implementations, datasets, browser-based experimentation environments, visualization tools, experimental testbeds, satellite constellations, and software supporting data collection and analysis.
While many of these resources have become widely adopted within individual research communities, they are often documented independently, use inconsistent terminology, and overlap in functionality.

As the Space Research Group (SPACERG) develops a shared registry of research infrastructures, it has become apparent that simply maintaining a list of available tools is insufficient.
Users require a consistent method of understanding _what role_ a resource plays within the research ecosystem, how it complements other resources, and where it fits within an experimental workflow.
A common typology also improves discoverability, assists researchers in selecting appropriate infrastructures, and enables more consistent metadata across independently maintained registries.

The purpose of this document is to establish a common vocabulary that lets researchers classify and discover research infrastructures relevant to space networking consistently.
The registry will keep changing as tools appear and disappear, but its records are only comparable over time if the classes stay the same.
The classes are therefore defined here, and adding or changing one requires an update to this document.
The typology is intended to support the SPACERG registry, facilitate interoperability with other research infrastructure catalogs, and provide a foundation for future standardization efforts within the IRTF and IETF research communities.

# Conventions and Definitions

{::boilerplate bcp14-tagged}

# The typology

The categories are based on the primary research purpose each resource serves.
Software architecture and implementation language proved to be poor discriminators: two resources built on the same framework and written in the same language may occupy entirely different positions in an experimental workflow.
This functional approach accommodates both software and non-software research assets and remains applicable as new technologies are introduced.

The categories are the following, under the names used by the registry:

-   **Simulator**, modeling network behavior using abstract representations (e.g., flow-level, packet-level, or discrete-event) to support scalable experimentation without executing real protocol stacks.
-   **Emulator**, reproducing the timing and topology of target systems while executing real protocol implementations and operating-system network stacks.
-   **Testbed**, offering physical or hybrid environments with real links, such as terminal deployments and ground stations, for integrated experimental evaluation.
-   **In-orbit platform**, representing operational or experimental space assets (research satellites, constellations, and hosted payloads) that provide real-world experimentation opportunities.
-   **Dataset**, including curated measurement datasets, reference scenarios, and live data services such as orbital-element feeds.
-   **Measurement resource**, used to produce new measurements or analyze public datasets. This includes measurement tools, such as browser-integrated extensions, terminal-telemetry collectors and benchmarking frameworks, and measurement methods, such as Internet scanning.
-   **Implementation**, providing runnable protocol stacks, proxies, and flight software deployed in experiments, such as Bundle Protocol implementations, non-terrestrial-network radio access stacks, and performance-enhancing proxies.
-   **Library**, providing reusable building blocks embedded by other resources, such as orbit propagators, contact-plan generators, and routing libraries.
-   **Design tool**, used to design or analyze networks and experiments without reproducing a network, such as contact plan design, constellation sizing, resilience analysis, and workload generation.
-   **Visualizer**, supporting analysis, interpretation, and presentation of orbital and network state.
-   **Research platform**, offering orchestration and service environments for experimentation, such as satellite edge-computing and serverless frameworks.

The registry vocabulary additionally reserves a small set of auxiliary labels (Meta-resource, Commercial / service, Unresolved, Other) for resources that fall outside these research categories or that await classification.

These categories cover the current SPACERG registry, but they are not intended to be exhaustive. For instance,
digital twins, AI-assisted experimentation platforms, workflow management systems, and cloud-based experimentation environments may need a class of their own if enough of them appear.
Until then, they are recorded under the closest existing class.

## Choosing a class

Each record carries a single class, chosen by the main use of the resource.
It is RECOMMENDED to choose the class by asking the following questions in order, where the first one answered with yes gives the class.

1. Is the asset in orbit? It is an In-orbit platform.
2. Does it give access to real links? It is a Testbed.
3. Is the resource itself data, such as a dataset, a live feed, or a set of scenarios? It is a Dataset.
4. Is it mainly used to measure or analyze real networks or other resources? It is a Measurement resource.
5. Does it mainly host or orchestrate applications for experiments? It is a Research platform.
6. Does it reproduce a network? It is an Emulator if real protocol stacks run over it in real time, and a Simulator otherwise.
7. Is it a protocol stack, a proxy, or flight software? It is an Implementation if it runs on its own, and a Library if other software embeds it.
8. Is it used on its own to design or analyze networks or experiments, for example contact plans or constellations? It is a Design tool.
9. Is it another building block for other tools, such as an orbit propagator? It is a Library.
10. Does it mainly display orbital or network state? It is a Visualizer.

Emulated links do not count as real links, so a setup built on them is not classed as a Testbed.

Many resources fit more than one class, so the order of the questions matters.
It follows two considerations:

-   Questions that can be answered from facts come first. Whether an asset is in orbit, gives access to real links, or consists of data can usually be checked without judging its purpose.
-   Among the remaining questions, the more specific uses come before the more general ones. A measurement tool or a research platform may contain an emulator, and a simulator may contain a real protocol stack, so the use of the whole resource is considered before that of its parts. Visualization comes last, because many resources include it without it being their main use.

The procedure is a recommendation and not a requirement, because several questions ask for the main use of a resource, and curators may reasonably differ on that.
If the class is chosen in another way, the record SHOULD give the reason.

A testbed and the datasets it produces are described by separate records, because they may have different licenses, contacts and lifecycles.

## Methodology

The typology was developed from the resources in the registry, which were collected in three ways.
The participants of a Dagstuhl seminar assembled an initial collection in February 2026 {{DAGSTUHL}}.
Systematic literature and web sweeps extended it in July and December 2026, and members of the community submitted further resources.

## Development of the classification

RFC Editor: please remove this section before publication.

This section records how the classes and the properties of a record changed as the typology was applied to the collected resources, and which cases remain difficult.

The questions in {{choosing-a-class}} were written after reviewing the first eight resources submitted by the community.
Four of the eight were recorded under a different class from the one submitted.
The differences were between testbed and emulator, simulator and emulator, testbed and measurement, and dataset and measurement.

The classes changed in two ways.
The first was the addition of a class for design and analysis tools.
A few resources design contact plans or constellations, generate synthetic traffic, or study attacks on links, without reproducing a network or running a protocol stack.
They were first recorded as implementations, but they do not match that definition, so the Design tool class was added.
It is broader than the other classes, and comments from the research group on its name and scope are welcome.
The second was the renaming of two classes.
"Dataset / data" became "Dataset", because the two words overlap, and "Measurement" became "Measurement resource", because the class covers both tools and methods.

Two properties of a record were also revised.
The registry first had separate fields for dynamics and protocol layers.
These suited simulators and emulators, but their meaning varied across the other classes: dynamics could refer to orbital dynamics, contact plans or link conditions, and seldom applied to datasets.
Both are now part of the technical description defined in {{technical-description}}.
The registry also gave each resource a maintenance state, which was a judgment based mostly on recent updates.
A comment from the community noted that stable software may see no updates for years and still be useful.
The state was therefore replaced by the two dates defined in {{provenance-and-dates}}, which readers can check for themselves.

Some resources remain difficult to describe with a single class.
The following four cases affected the design of the registry, and curators may still disagree about them.

The first is the boundary between simulation and emulation.
Researchers often want to know whether a resource runs real protocol stacks, but the class does not always show this.
Some emulators run unmodified containers over shaped links, some simulators embed a real transport implementation, and some resources do either depending on how they are configured.
For this reason, the registry records execution fidelity separately from the class.

The second is the difference between a project and a resource.
For instance, a testbed and the measurement traces it publishes may have different licenses, contacts and lifecycles, so they are described by separate records under different classes even when one produces the other.
Several projects have records in the registry under multiple classes.

The third is that the distinction between a library and an implementation depends on how a resource is used.
The same code can run as a standalone protocol stack or be embedded in other software, and the class records the more common use.

The fourth is that in-orbit platforms and testbeds are accessed in similar ways, usually by joining an experimenter program.
The class records where the asset is, and the access conditions are described separately.

None of the collected resources have so far required the Unresolved or Other labels.
This does not show that the classes are complete, because the collection comes from a community with similar views of what counts as a research resource.
A search in adjacent fields would probably find resources that do not fit.

# Describing a resource

The class records the main use of a resource, but it is not enough to compare two resources of the same class.
This section defines the other properties that a record carries, so that registries maintained independently can describe resources in the same terms.
The field names, file format and validation rules are documented with the registry {{REGISTRY}} and may change without an update to this document.

## Required and optional properties

The requirements in this section apply to registries that follow this typology.

A record MUST include:

-   the name of the resource;
-   exactly one class from {{the-typology}};
-   a one-line description;
-   one or more domains from {{domains}};
-   a URL for the resource or for information on how to access it.

A record SHOULD include the execution fidelity, a technical description, the license or terms of use, a contact, and the two dates defined in {{provenance-and-dates}}.
It SHOULD also include the scale, inputs and outputs where they apply.
A record MAY include further information, such as a publication, the implementation language, and notes.

A property that does not apply, or is not known, is left out or marked as such.

## Domains

A record lists one or more domains, which are the areas of space networking the resource applies to.
Domains are independent of the class.

-   **LEO**: networks of satellites in low Earth orbit, including broadband constellations.
-   **Deep space / DTN**: networks with long delays or scheduled contacts, and delay- and disruption-tolerant networking in general.
-   **IoT**: low-rate communication between satellites and constrained devices.
-   **NTN-5G**: non-terrestrial networks based on 3GPP specifications.
-   **GEO / DVB**: geostationary systems and links based on the DVB standards.
-   **Optical**: free-space optical links between satellites or to the ground.
-   **Orbital compute**: processing, storage and application hosting in orbit.
-   **Ground segment**: ground stations, gateways and user terminals.
-   **Orbits / astro**: orbital data, propagation and constellation geometry.
-   **Security**: attacks, defenses and resilience.
-   **Transport**: transport protocols and performance-enhancing proxies over satellite paths.
-   **Other**: areas not covered above.

## Execution fidelity

Execution fidelity states whether real protocol implementations run when the resource is used.
It is recorded separately from the class, because some emulators and simulators can use either real or modeled protocols, depending on how they are configured.

-   **Yes**: the protocols under study run as real implementations, for example in an operating-system network stack.
-   **Partial**: some of them run as real implementations and others are modeled, or this depends on the configuration.
-   **No**: the protocols are modeled.
-   **Not applicable**: the resource does not execute protocols, as with most datasets.

## Technical description

The technical description is a short free text.
One field is used for all classes, because no fixed set of technical properties applies to all of them: orbital dynamics matter for a simulator, for example, but not for a dataset of measurements.
It SHOULD cover the following points where they apply, depending on the class:

-   **Simulator, Emulator, Library, Design tool, Visualizer**: Say how orbital dynamics or contacts are defined, for example by orbital elements and a named propagator or by a contact plan, and which protocol layers or network functions are covered.
-   **Implementation**: Give the protocols, versions and extensions supported and, where relevant, how contacts are configured.
-   **Dataset**: Say what is measured or described, how, from where and over what period, and give the data formats.
-   **Measurement resource**: Say what is measured, how, and from where.
-   **Testbed, In-orbit platform, Research platform**: Describe the links and hardware, and what experimenters can run.

For the auxiliary labels, it says what the resource provides, and which networks or protocols it covers.
The registry gives this guidance to contributors, together with examples, and may refine it without an update to this document.

## Scale, inputs and outputs

-   **Scale**: the largest scale demonstrated, with its unit and preferably the publication that reports it. For a dataset, this is its extent, such as the number of sites and the period covered.
-   **Inputs**: the data or configuration the resource takes. Leave out for a dataset.
-   **Outputs**: the data or results the resource produces.

## Provenance and dates

A record states how the resource was found: in the initial community collection, in a later search, or through a submission.
It also carries two dates, which are to be read together.

-   **Last verified** is when the link and the activity date of the record were last checked.
-   **Last activity** is the date of the most recent release, repository push or data update known at that time. For a resource without a public repository, it is the most recent public evidence of operation or, if the resource has ended, the end date.

Activity after the last verification is not reflected in the record.
The last activity date is not a measure of quality: a resource that is no longer changing may still be in wide use.

# The SPACERG Registry

The typology in this document is implemented by a community registry maintained by SPACERG in the repository that also hosts this document, and published as a searchable page with JSON and CSV exports {{REGISTRY}}.
Each resource is described by one machine-readable record that carries its class, the properties defined in {{describing-a-resource}}, a license and a named contact.

Additions and corrections can be submitted through the registry page or its repository.
The class of each submission is reviewed against the questions in {{choosing-a-class}} before the record is added.
To be included, a resource should be specific to space or satellite networking, usable by others through a public artifact or a documented access program, and verifiable through a working URL and, where claims matter, a publication.

Registry entries are point-in-time observations: tools change and URLs move.
Each record therefore carries the two dates defined in {{provenance-and-dates}}.
Records are re-verified periodically.

The registry does not label resources as maintained or unmaintained.
A tool with no recent activity may still be in wide use, so the dates are given and the judgment is left to the reader.
Resources that are no longer developed are kept, because they remain relevant as baselines against which published results were obtained.

# Relationship to other SPACERG work

This typology and the registry that implements it are complementary to the registry of announced, filed and deployed satellite constellations maintained by the research group {{CONSTELLATIONS}}.
This work catalogs what researchers can experiment with; that one catalogs what is being built and what has been claimed.
The two use the same contribution model, the same validation approach and the same publication mechanics, and are intended to be usable together.

One design choice is shared between them.
A record describes a single resource, under this typology, or a single authorization, in the constellation registry, and a project-level or operator-level view is composed from the records by whoever needs one.
Both registries also treat their entries as observations at a date and carry the date with the claim.

# Security Considerations

This document defines a vocabulary for describing research infrastructures and introduces no protocol mechanisms.
The registry that implements it records public information about publicly available resources.

Entries link to third-party code, data and services.
Inclusion in the registry carries no security assessment of what a link points to, and readers running registry-listed software should evaluate it as they would any other third-party dependency.

# IANA Considerations

This document has no IANA actions.

--- back

# Acknowledgments
{:numbered="false"}

The initial collection of research resources was assembled by the participants of Dagstuhl Seminar 26062, "Connected Space: Challenges and Opportunities in Satellite Computing and Networking", held from 1 to 4 February 2026.
The seminar page lists its organizers and participants {{DAGSTUHL}}, and the authors thank all of them.
The authors also thank everyone who has submitted or corrected entries since then.
