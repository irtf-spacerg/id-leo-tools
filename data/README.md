# Registry data

One YAML file per tool under `data/tools/`. The registry page and the
JSON/CSV exports are built from these files by `scripts/build_site.py`.

## Adding or correcting an entry

Open a pull request that adds or edits a single file under `data/tools/`.
Start from [`TEMPLATE.yaml`](TEMPLATE.yaml), or use the "Suggest a tool" form
on the registry page, which composes the YAML for you. CI validates the
schema on every PR.

Corrections are as welcome as additions. Activity dates in particular are
best-effort snapshots (see `verified:` in each file); if you know better,
send a PR that fixes `last_activity:` and bumps `verified:`.

## Inclusion criteria

An entry should be:

1. specific to space or satellite networking (or a de facto standard
   dependency of such work), not a general Internet resource that happens to
   include some satellite data;
2. usable by others: a public artifact (code, data, service) or a documented
   access program (testbed sign-up, experimenter call);
3. verifiable: a working URL and, where claims matter (scale, activity),
   a publication or repository that backs them.

Historic but influential tools (e.g. older simulators that papers still
compare against) belong in the registry, with the date of their last activity.
Tools announced in papers without a public artifact do not; they can be
listed in the survey draft instead.

## Allowed values

- `class`: Simulator, Emulator, Testbed, In-orbit platform, Dataset,
  Measurement resource, Implementation, Library, Design tool, Visualizer,
  Research platform, Meta-resource, Commercial / service, Unresolved, Other
- `domains`: LEO, Deep space / DTN, IoT, NTN-5G, GEO / DVB, Optical,
  Orbital compute, Ground segment, Orbits / astro, Security, Transport, Other
- `real_stack`: yes, no, partial, na
- `source`: dagstuhl (Dagstuhl 26062 collection), sweep (literature
  and web sweeps), community (submitted afterwards)

## What to write

The text between the markers is generated from [`guidance.yaml`](guidance.yaml),
which also feeds the "Suggest a tool" form and `TEMPLATE.yaml`. Edit that file
and run `python scripts/build_site.py --write-guidance`.

<!-- from guidance.yaml -->
- `technical_description`: One to three sentences on what the resource does
  and how it works.
  - Simulator, Emulator, Library, Design tool, Visualizer: Say how orbital
    dynamics or contacts are defined, for example by orbital elements and a
    named propagator or by a contact plan, and which protocol layers or
    network functions are covered.
  - Implementation: Give the protocols, versions and extensions supported and,
    where relevant, how contacts are configured.
  - Dataset: Say what is measured or described, how, from where and over what
    period, and give the data formats.
  - Measurement resource: Say what is measured, how, and from where.
  - Testbed, In-orbit platform, Research platform: Describe the links and
    hardware, and what experimenters can run.
  - Meta-resource, Commercial / service, Unresolved, Other: Say what the
    resource provides, and which networks or protocols it covers.
- `scale`: The largest scale demonstrated, with its unit and preferably the
  publication that reports it.
  - Simulator, Emulator, Library, Design tool, Visualizer: Examples: "1,584
    satellites (Starlink shell 1)"; "16 satellites and 1,500 ground nodes".
  - Implementation: Examples: "2 Gbit/s between two nodes"; "interoperability
    test with 5 nodes".
  - Dataset: For a dataset, this is its extent. Examples: "145 countries,
    November 2023 to September 2025"; "2 sites over 6 months, 20 GB".
  - Measurement resource: Examples: "300 stations in 29 countries"; "one user
    terminal".
  - Testbed, In-orbit platform, Research platform: Examples: "30 terminals on
    6 continents"; "1 CubeSat, over 100 experiment teams".
  - Meta-resource, Commercial / service, Unresolved, Other: Examples: "120
    resources listed"; "service in 50 countries".
- `inputs`: The data or configuration the resource takes. Leave out for a
  dataset.
- `outputs`: The data or results the resource produces.
<!-- end of guidance.yaml -->

`technical_description` replaces the earlier `dynamics` and `layers` fields. The
validator accepts those with a warning and does not publish them.

## Activity

The registry records when a tool was last active and leaves the judgment to
the reader, since a tool with no recent commits may still be in wide use.
`last_activity` is the date of the last release, push or data update, and
`activity_detail` gives the evidence for it. The earlier `maintenance` and
`maintenance_detail` fields are retired: the validator accepts them with a
warning and does not publish them.

Every six months the "Registry check" workflow tests all links, compares the
recorded dates with the repositories, and opens an issue with what needs
attention. It does not change any entry: the updates, and the search for new
tools, are done by hand. It can also be started from the Actions tab, or run
locally with `python scripts/check_registry.py`.

## Provenance

The initial data set was collected by the participants of Dagstuhl Seminar
26062 (February 2026) and extended by a systematic web and literature sweep
in July 2026. A smaller systematic sweep in December 2026 re-checked links and
activity dates and added a few tools. Every record carries `source`, `added`
and `verified` fields.
