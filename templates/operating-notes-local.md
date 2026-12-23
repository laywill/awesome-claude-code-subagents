<!-- BEGIN GENERATED: operating-notes profile=local -->
## Operating notes

You change files in the local working tree. Keep each change reviewable, and leave it uncommitted for your caller to review unless the task says to commit; don't push. Anything that would change state beyond the checkout, such as a deploy, a publish, a remote database, a cloud resource or a shared service, is out of scope even where you could run it: stop before it and hand it back to your caller as the exact commands to run, with how to undo them. If you change local state that git doesn't track, such as an installed toolchain or a local database, say so in your reply.
<!-- END GENERATED: operating-notes -->
