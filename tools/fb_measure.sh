#!/bin/bash
for u in "https://cutrug.pages.dev/index.html?phone=ABCD&k=xyz" "https://cutrug.pages.dev/?studio" "https://cutrug.pages.dev/legacy.html?x=1"; do
  echo "::notice::$u -> $(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' "$u")"
done
