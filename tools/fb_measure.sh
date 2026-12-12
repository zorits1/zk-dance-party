#!/bin/bash
# Firebase nyilvános olvasások mérete (bájt) – a TV/telefon induláskor ezeket kérheti le
B=https://zk-dance-party-default-rtdb.europe-west1.firebasedatabase.app
q() { n=$(curl -s -m 60 "$B/$1.json$2" | wc -c); gz=$(curl -s -m 60 -H 'Accept-Encoding: gzip' "$B/$1.json$2" | wc -c); echo "::notice::$1$2 = $n B (gzip: $gz B)"; }
q moves '?orderBy=%22$key%22&limitToLast=300'
q moves '?shallow=true'
q movemeta ''
q custom ''
q choreo ''
q learnmix ''
q moveban ''
q cfg ''
q songs '?orderBy=%22dancers%22&limitToLast=400'
q songs '?orderBy=%22dancers%22&limitToLast=200'
q songs '?orderBy=%22dancers%22&limitToLast=60'
q songs '?shallow=true'
q ratings '?orderBy=%22ts%22&limitToLast=3000'
q ratings '?orderBy=%22ts%22&limitToLast=800'
q lb ''
q mocap_idx ''
q country ''
