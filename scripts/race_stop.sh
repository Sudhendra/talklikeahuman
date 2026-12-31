# Runs on the rented machine. Deletes it after the given number of seconds, even if nobody is connected.
sleep "$1"
get() { tr '\0' '\n' < /proc/1/environ | sed -n "s/^$1=//p"; }
while true; do
  curl -s -m 20 -H 'content-type: application/json' "https://api.runpod.io/graphql?api_key=$(get RUNPOD_API_KEY)" \
    -d "{\"query\":\"mutation{podTerminate(input:{podId:\\\"$(get RUNPOD_POD_ID)\\\"})}\"}"
  sleep 30
done
