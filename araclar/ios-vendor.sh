#!/usr/bin/env bash
# npx cap sync ios'tan SONRA çalıştır: eklentilerin iOS kaynaklarını ios/App/vendor içine kopyalar ve
# CapApp-SPM/Package.swift yollarını oraya çevirir. Böylece repo/zip, node_modules olmadan doğrudan
# Xcode'da açılıp derlenebilir (Emre'nin Mac'inde komut gerekmez).
set -euo pipefail
cd "$(dirname "$0")/.."
PKG=ios/App/CapApp-SPM/Package.swift
V=ios/App/vendor
rm -rf "$V"; mkdir -p "$V"
grep -o 'path: "../../../node_modules/[^"]*"' "$PKG" | sed 's/path: "..\/..\/..\///; s/"$//' | while read -r src; do
  name=$(grep -o "name: \"[^\"]*\", path: \"../../../$src\"" "$PKG" | sed 's/name: "\([^"]*\)".*/\1/')
  mkdir -p "$V/$name/ios"
  cp -R "$src/ios/Sources" "$V/$name/ios/"
  python3 - "$src/Package.swift" "$V/$name/Package.swift" <<'PY'
import re,sys
s=open(sys.argv[1]).read()
s=re.sub(r',\s*\.testTarget\([^)]*\)\s*\)','',s,flags=re.S)   # test hedefini çıkar
s=re.sub(r',\s*\.testTarget\(.*?\)\s*(?=\])','',s,flags=re.S)
open(sys.argv[2],'w').write(s)
PY
  sed -i.bak "s#path: \"../../../$src\"#path: \"../vendor/$name\"#" "$PKG"; rm -f "$PKG.bak"
done
echo "vendor hazır:"; ls "$V"
