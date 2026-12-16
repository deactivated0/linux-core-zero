# Optimization

Ask which matters most: installed space, idle memory, responsiveness, game latency, throughput, battery, stability, security or portability. Do not optimize a metric the user did not choose at the expense of required functionality.

Measure or estimate component sizes separately: kernel, modules, firmware, userspace, optional apps, build tools, filesystem allocator/snapshot effects. Use staged artifact sizes for actual data when available; label estimates as estimates. Remove optional services/dev packages only after dependency and recovery review. Choose architecture-specific tuning, compression, compiler/LTO, scheduling and power policies only when supported by the pinned components and hardware; avoid unsupported or security-weakening flags. Do not assume newer kernels or aggressive compiler tuning are faster.

Keep the build usable, recoverable and maintainable. Document each tuning choice, expected effect and trade-off. Boot time, idle memory, input latency, workload throughput and physical performance are only measurable after the user boots the installed OS. No pre-install OS tests and no fabricated benchmarks.
