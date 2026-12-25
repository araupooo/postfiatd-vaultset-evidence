#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream
# commit exists and that the cited VaultSet anchors are present at
# that commit. It does not build or execute the upstream code, and it
# does not verify any behavioural claim in the report.
set -euo pipefail
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cd "$WORK"
git init -q
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD="$(git rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "HEAD $HEAD does not match pin $PIN" >&2
  exit 1
fi
echo "PIN VERIFIED $PIN"
grep -n "VaultSet::checkExtraFeatures" src/xrpld/app/tx/detail/VaultSet.cpp
grep -n "VaultSet::preflight" src/xrpld/app/tx/detail/VaultSet.cpp
grep -n "VaultSet::preclaim" src/xrpld/app/tx/detail/VaultSet.cpp
grep -n "VaultSet::doApply" src/xrpld/app/tx/detail/VaultSet.cpp
grep -n "TRANSACTION(ttVAULT_SET, 66, VaultSet," include/xrpl/protocol/detail/transactions.macro
grep -n "featureSingleAssetVault" include/xrpl/protocol/detail/transactions.macro | head -1
grep -n "lsfVaultPrivate" include/xrpl/protocol/LedgerFormats.h
grep -n "tecLIMIT_EXCEEDED" include/xrpl/protocol/TER.h | head -1
grep -n "temMALFORMED = -299" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
