# ollama_to_backchain.py

import re
import requests
from backchaining import *


print("Enter your text. Start be describing the facts and rules of your problem domain\n\
      as you know them. Then ask your question.\n\
      Type END on a line by itself to finish:")

lines = []

while True:
    line = input()
    if line == "END":
        break
    lines.append(line)

userprompt= "\n".join(lines)
textprompt = "Translate the following into Prolog-like first-order logic statements.\n" +\
          "Return only single predicates or implications.\n" +\
          "Do not show the exists and forall quantifiers.\n" +\
          "Do not include explanations.\n" +\
          "Do not include Markdown.\n" +\
          "Do not include check marks or emojis.\n" +\
          "Output only facts, rules and a query with ?- prefix.\n" + userprompt

url = "http://localhost:11434/api/generate"

payload = {
        "model": "qwen3",
        "prompt" : textprompt,
        "stream": False
}

response = requests.post(url, json=payload)

with open('FirstOrderLogic.txt', 'w', encoding='utf-8') as file:
        file.write(response.json()["response"])
        
print("File FirstOrderLogic.txt generated\n\n")


# regular expressions for fact, rule and query
regex_fact = r"^([a-z][a-zA-Z0-9_]*)\(([^)]+)\)\.?$"
regex_rule = r"^([a-z][a-zA-Z0-9_]*\s*\(.*\))\s*:-\s*(.+)\.?$"
regex_query = r"^\?- ([a-z][a-zA-Z0-9_]*)\((.*)\)\s*\.?$"

with open('FirstOrderLogic.txt', 'r', encoding='utf-8') as src,\
        open('FOL_kb.txt', 'w', encoding='utf-8') as dest1,\
	 open('FOL_query.txt', 'w', encoding='utf-8') as dest2:
        for line in src:
                        line = line.rstrip()
                        match1 = re.match(regex_fact, line)
                        match2 = re.match(regex_rule, line)
                        match3 = re.match(regex_query, line)

                        if match1 or match2:
                                dest1.write(line)
                                dest1.write("\n")
                        elif match3:
                                line = line.lstrip("?- ")
                                dest2.write(line)
                                dest2.write("\n")
                        else:
                                print(f"no match for line: {line}\n")


KB.read_file('FOL_kb.txt')
KB.uniquify()
KB.show()
print()

print("Files FOL_kb.txt and FOL_query.txt generated\n")
with open('FOL_query.txt', 'r', encoding='utf-8') as src:
        thequery = src.readline().strip()
        thequery = thequery.rstrip(".")

#result = janus.query_once(thequery)

result = backward_chain(Predicate(thequery))

print("You stated and asked ...\n")
print(userprompt)

if result == 'FAIL':
        print("\nThe answer is NO\n\n")
elif result == []:
        print("\nThe answer is YES\n\n")
else:
        print("\nThe answer is YES with")
        print(result)
        print()
        