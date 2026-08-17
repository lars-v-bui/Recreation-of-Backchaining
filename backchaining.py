#Lars Voigt-Bui

import re
import string
import copy

NUM = 1

class KnowledgeBase:
    def __init__(self):
        self.facts = []
        self.rules = []

    def read_file(self, filename):
        tocomplete = False
        compl_rule = ""
        
        with open(filename, 'r') as file:
            for line in file:
                line = line.strip("\n")  
                if tocomplete:
                    line = line.lstrip(" \t").rstrip("\n")
                    compl_rule += line
                    #if line[-1] == '.':
                    if re.match(r".*\.\s*$", line):
                        #print(compl_rule)
                        self.add_rule(compl_rule)
                        tocomplete = False                
                elif is_factstring(line):
                    #print(line)
                    self.add_fact(line)
                elif is_rulestring(line):
                    #print(line)
                    self.add_rule(line)
                elif is_partialstring(line):
                    line = line.rstrip("\n")
                    compl_rule += line
                    tocomplete = True
                else:
                    pass
        return
                

    def add_fact(self, factstr):
        newfact = Fact(factstr)
        self.facts.append(newfact)   
        #print('New fact added ...\n')
        return

    def add_rule(self, rulestr):
        newrule = Rule(rulestr)
        self.rules.append(newrule)
        #print('New rule added ...\n')
        return

    def show(self):
        for f in self.facts:
            print(f)
        print()
        for r in self.rules:
            print(r)
            print()
        print()
        return

    def uniquify(self):
        vars = []
        varnums = {}
        num = 0
        for f in self.facts:
            for i in range(len(f.predicate.args)):
                if is_variable(f.predicate.args[i]):
                    f.predicate.args[i] += str(num)
            num+=1
        for r in self.rules:
            for i in range(len(r.head.args)):
                if is_variable(r.head.args[i]):
                    r.head.args[i] += str(num)

            for i in range(len(r.body)):
                for j in range(len(r.body[i].args)):
                    if is_variable(r.body[i].args[j]):
                        r.body[i].args[j] += str(num)
            num+=1
        return
    
                    

class Predicate:
    def __init__(self, predstr):
        regex = r"([a-z][a-zA-Z0-9_]*)(\(.*\))"

        match = re.match(regex, predstr)
        assert(match)

        self.predname = match.group(1)
    
        self.args = match.group(2) #.lstrip().rstrip().split(',')
        self.args = self.args.lstrip('(').rstrip(')').split(',')
        self.args = [x.lstrip(' ') for x in self.args]

    def deep_copy(self):
        return copy.deepcopy(self)
    
    def __str__(self):
        predstr = self.predname + "("
        for x in self.args[:-1]:
            predstr += x + ", "
        predstr += self.args[-1] + ")"
        return predstr

class Fact:
    def __init__(self, predstr):
        self.predicate = Predicate(predstr.strip())

    def __str__(self):
        return self.predicate.__str__() + "."

    def deep_copy(self):
        return copy.deepcopy(self)

class Rule:
    def __init__(self, rulestr):
        regex1 = r"(.+)[ ]?:-[ ]?(.+)"   # head :- body
        regex2 = r"([a-z][a-zA-Z0-9_]*)(\(.*\)\.)" # body
        regex3 = r"[a-z][a-zA-Z0-9_]*\([a-zA-Z0-9, ]+\)[,\.]" # predicate

        match1 = re.match(regex1, rulestr)
        assert(match1)

        headstr = match1.group(1)
        self.head = Predicate(headstr)

        bodystr = match1.group(2)
        bodylist = re.findall(regex3, bodystr)  #bodystr.split(';')

        self.body = []
        for bpred in bodylist:
            bpred = bpred.lstrip(' ').rstrip(',.')
            self.body.append(Predicate(bpred))

    def __str__(self):
        rulestr = self.head.__str__() + " :- "
        for bpred in self.body[:-1]:
            rulestr += bpred.__str__() + ", "
        rulestr += self.body[-1].__str__() + "."
        return rulestr

    def deep_copy(self):
        return copy.deepcopy(self)
    

def is_blankline(x):
    regex = r"^\s*$"
    match = re.match(regex, x)
    if match:
        return True
    return False

def is_factstring(x):
    regex = r"[a-z][a-zA-Z0-9_]*\([a-zA-Z0-9 ,]*\)\."
    match = re.match(regex, x)
    if match:
        return True
    return False

def is_rulestring(x):
    regex = r".+[ ]*:-[ ]*.+\."
    match = re.match(regex, x)
    if match:
        return True
    return False

def is_partialstring(x):
    regex = r".*(,|:-)\s*"
    match = re.match(regex, x)
    if match:
        return True
    return False
    
    
def unifier(predicate1, predicate2):
    global NUM
    pred1 = predicate1.deep_copy()
    pred2 = predicate2.deep_copy()
    
    if pred1.predname != pred2.predname:
        return ('FAIL', None)
    if len(pred1.args) != len(pred2.args):
        return ('FAIL', None)

    args1 = pred1.args
    args2 = pred2.args
    
    NUM += 2

    renamings = [] #[[x,x+'1'] for x in pred1.args if is_variable(x)]
    
    subst = []
    for i in range(len(args1)):

        #print(f"unifying {args1[i]} with {args2[i]}")
        
        if is_variable(args1[i]):
            subst.append([args1[i], args2[i]])
        elif is_variable(args2[i]):
            subst.append([args2[i], args1[i]])
        elif args1[i] != args2[i]:
            # both are constants but different
            return ('FAIL', None)  # no unification possible
        else:
            # same constants
            pass

        apply_subst_to_subst(subst, renamings)
        
    return (subst, renamings)

def apply_subst(subs, lst):
    if subs == [] or lst == []:
        return
    for [old,new] in subs:
        for i in range(len(lst)):
            if lst[i] == old:
                lst[i] = new
    return

def apply_subst_to_pred(subs,pred):
    if subs == []:
        return
    for [old,new] in subs:
        for i in range(len(pred.args)):
            if pred.args[i] == old:
                pred.args[i] = new
    return

def apply_subst_to_predlist(subs, predlist):
    if subs == [] or predlist == []:
        return
    for i in range(len(predlist)):
        apply_subst_to_pred(subs, predlist[i])
    return


def apply_subst_to_subst(subs, othersubs):

    if subs == [] or othersubs == []:
        return
    for [old,new] in subs:
        for i in range(len(othersubs)):
            if othersubs[i][1] == old:
                othersubs[i][1] = new
    return

def is_constant(x):
    return x[0].islower()

def is_variable(x):
    return x[0].isupper()

def extract_answers(pred, subst):
    answ = []
    for [old,new] in subst:
        if old in pred.args:
            answ.append([old,new])
    return answ

def print_predlist(plist):
    print("[", end=" ")
    for p in plist:
        print(p, end=" ")
    print("]")
    return

# assume that a global KnowledgeBase objecgt KB exists


KB = KnowledgeBase()

def backward_chain(target):
    OPEN = [[target]]
    ANSWERS = [[[x,x] for x in target.args if is_variable(x)]]

    while OPEN != []:
        print("*******************************************")
        print(f"THIS IS NOW ON OPEN:\n")
        for i in range(len(OPEN)):
            if OPEN[i] == []:
                print("OPEN[i]")
                print(f"<--- {ANSWERS[i]}\n") 
            else:
                print_predlist(OPEN[i])
                print(f"<--- {ANSWERS[i]}\n") 
        print("***************************************\n")
            
            
        nextgoals = OPEN[0]
        goalansw = ANSWERS[0]

        OPEN = OPEN[1:]
        ANSWERS = ANSWERS[1:]
        
        if nextgoals == []:
            print(f"\nQuery {target} is SATISFIED\n")
            print(f"Answers: {goalansw}\n\n")
            return goalansw #'SUCCESS'
    
        frontgoal = nextgoals[0] # predicate only
        remaining = copy.deepcopy(nextgoals[1:])

        print("From OPEN ...\n")
        print(f"...front: {frontgoal}\n")
        
        # try for matching fact 
        unif = 'FAIL'
        for f in KB.facts:
            #print(f"...trying fact: {f}\n")

            (unif,rens) = unifier(frontgoal, f.predicate)

            if unif == 'FAIL':
                #print(f"Failure to unify {frontgoal} with fact {f.predicate}\n")
                continue

            print(f"{frontgoal} matching fact {f}...")
            print(f"(with unif: {unif})\n")
                
            newremaining = copy.deepcopy(remaining)
            newgoalansw = copy.deepcopy(goalansw)
    
            if unif == []:
                OPEN = [newremaining] + OPEN
                ANSWERS = [newgoalansw] + ANSWERS
            else:
                apply_subst_to_predlist(unif, newremaining)
                apply_subst_to_subst(unif, newgoalansw)

                OPEN = [newremaining] + OPEN
                ANSWERS = [newgoalansw] + ANSWERS

            '''
            print(f"NEW FRONT: ", end="")
            print_predlist(OPEN[0])
            print()
            print()
            '''
            
        if unif != 'FAIL':
            continue # cont while on top

        # no matching facts, try rules ...
        unif = 'FAIL' 
        for r in KB.rules:

            #print(f"...trying rule: {r}\n")

            head = r.head
            (unif, rens) = unifier(frontgoal, head)

            if unif == 'FAIL':
                #print(f"Failure to unify {frontgoal} with rule {r}\n")
                continue 

            print(f"{frontgoal} matching rule {r}")
            print(f"with unif: {unif}\n")
            
            newfronts = copy.deepcopy(r.body)
            newremaining = copy.deepcopy(remaining)
            newgoalansw = copy.deepcopy(goalansw)
            
            if unif == []:
                OPEN = [newfronts + remaining] + OPEN
                ANSWERS = [newgoalansw] + ANSWERS
            else:
                #apply_subst(rens, newfronts) # from unifier
                print(f"applying unif {unif} to newfronts:", end=" ")
                print_predlist(newfronts)
                apply_subst_to_predlist(unif, newfronts)
                print(f"applying unif {unif} do newremaining", end=" ")
                print_predlist(newremaining)
                apply_subst_to_predlist(unif, newremaining)

                print()
                print("NEW to OPEN:", end=" ")
                print_predlist(newfronts + newremaining)
                print()

                apply_subst_to_subst(unif, newgoalansw)
                
                OPEN = [newfronts + newremaining] + OPEN
                ANSWERS = [newgoalansw] + ANSWERS
                

    if unif == 'FAIL':
        print(f"\nFAIL: Cannot satisfy {frontgoal} \n\n")
    return 'FAIL'



