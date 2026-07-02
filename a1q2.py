'''
Name: Charmaine Chee Hing Yi 
Student ID: 33520399
Question: A1Q2
'''
import sys


def bwt(text):
    '''
    generates the BWT string and suffix array

    params: 
    1. text (str): input string

    returns: 
    1. bwtString (str): 
    2. suffixArray (list): 
    
    '''

    #1. append $ at the end of text
    text = text + '$'
    cyclic_rep = []
    #2. cretae tuples of suffix and starting index
    for i in range(len(text)): 
        
        suffix = text[i:]
        tuple = (suffix, i)
        cyclic_rep.append(tuple)

    #3. sort the suffix 
    cyclic_rep.sort()
    #print(cyclic_rep)

    #4.loop through list and get suffix array 
    suffixArray = [item[1] for item in cyclic_rep]
    #print(suffixArray)

    bwtString = "".join([text[i-1]for i in suffixArray])
    #print(bwtString)

    return bwtString , suffixArray


def precompute(bwtString):
    """
    computes the rank dictionary and nOccurrences matrix in O(n) time

    params:
    1. bwtString (str): the computed BWT string of the text

    return:
    1. rank
    2. nOccurrences
    """
    chars_counter = {}
    for i in bwtString: 
        chars_counter[i] = chars_counter.get(i, 0) + 1

    #sort only unique chars, O(1)
    #strictly bounded by 90 ascii chars
    unique_chars = sorted(chars_counter.keys())
    #compute the rank
    rank = {}
    current_rank = 1
    #calculate cumulative positions
    for i in unique_chars: 
        rank[i] = current_rank
        current_rank += chars_counter[i]
    #compute the nOccurrences o(n*|sigma|)
    nOccurrences ={char: [0] for char in rank.keys()}
    count = {char: 0 for char in rank.keys()}

    for char in bwtString:
        count[char] += 1

        for key in rank.keys():
            nOccurrences[key].append(count[key])

    return rank , nOccurrences


def bwtSearch(sp,ep, pattern_i, allowed_dist, suffixArray, pattern, rank, nOccurrences, memo=None ):
    """
    recursive backward search on pat, under the condition of edit dist <= 1
    uses memoiziation to avoid overlapping search in recursion tree

    params: 
    sp (int): Start pointer of the active BWT range.
    ep (int): End pointer of the active BWT range.
    pattern_i (int): Current index being matched in the pattern (scanned right-to-left).
    allowed_dist (int): Remaining error budget (1 or 0).
    suffixArray (list): The precomputed Suffix Array.
    pattern (str): The search pattern.
    rank (dict): The First occurrence array.
    nOccurrences (dict): The BWT tally matrix.
    memo (dict): Cache for overlapping states to ensure O(m^2 * |Sigma|) bound.
    
    returns: 
    results: a set of tuples containing (matched_text_index, distance_used).
    
    """

    if memo is None: 
        memo = {} #init memo

    #current state
    #if evaluated this state, return it to avoid exponential branching
    state = (sp, ep, pattern_i, allowed_dist)
    if state in memo: 
        return memo[state]

    #base case: search range closes, chars dont exist in the text
    results = set()
    #set because they may be different paths to get the same results
    if sp > ep: 
        return set()
    
    #base case when pattern matched
    if pattern_i < 0: #o(n)
        actual_dist = 1 - allowed_dist #(0 if budget is 1, 1 if budget is 0)
        #all all exact matches found in the current block
        for i in range(sp, ep + 1):
            text_i = suffixArray[i-1]
            item = (text_i, actual_dist)
            results.add(item)

        if allowed_dist == 1: #there is still an error budget allowed
            #check if theres a character inserted in front of the match
            for loop_char in rank.keys(): #loop through each char in the rank (unique chars)
                if loop_char == '$': 
                    continue
                char_sp = rank[loop_char] + nOccurrences[loop_char][sp-1]
                char_ep = rank[loop_char] + nOccurrences[loop_char][ep] - 1

                if char_sp <= char_ep: 
                    for i in range(char_sp,char_ep+1):
                        text_i = suffixArray[i-1]
                        item = (text_i, 1)
                        results.add(item)
        memo[state] = results
        return results
    

    char = pattern[pattern_i]
    #case1: exact match
    if char in rank: 
        new_sp = rank[char] + nOccurrences[char][sp-1]
        new_ep = rank[char] + nOccurrences[char][ep] - 1
        #recursion without decrementing the error bduget
        results.update(bwtSearch(new_sp, new_ep, pattern_i - 1, allowed_dist, suffixArray, pattern, rank , nOccurrences, memo))

    #case2: error branches
    if allowed_dist == 1:
        #deletion, skips the current pat char
        results.update(bwtSearch(sp, ep, pattern_i -1, 0,suffixArray, pattern, rank , nOccurrences, memo))

        #loop through all possible chars
        for loop_char in rank.keys(): #|sigma| recursive calls
            if loop_char == '$':
                    continue
            char_sp = rank[loop_char] + nOccurrences[loop_char][sp-1]
            char_ep = rank[loop_char] + nOccurrences[loop_char][ep] - 1

            #substitution
            results.update(bwtSearch(char_sp, char_ep, pattern_i, 0,suffixArray, pattern, rank , nOccurrences, memo))
            #insertion
            results.update(bwtSearch(char_sp, char_ep, pattern_i -1, 0,suffixArray, pattern, rank , nOccurrences, memo))

        if pattern_i >=1:
            #transposition
            prev_char = pattern[pattern_i - 1]
            #looks at rows in bwt matrix containing the prev character
            if char in rank and prev_char in rank:
                #check the range for the preceding chars
                prev_sp = rank[prev_char] + nOccurrences[prev_char][sp-1]
                prev_ep = rank[prev_char] + nOccurrences[prev_char][ep] - 1

                if prev_sp <= prev_ep: 
                    #takes the range where it found the current char, looks for prev char preceding it
                    prev_sp2 = rank[char] + nOccurrences[char][prev_sp-1]
                    prev_ep2= rank[char] + nOccurrences[char][prev_ep] - 1

                    #skip over both the current and prev char, moving to the next char in pattern
                    #distance_allowed now have 0 left
                    results.update(bwtSearch(prev_sp2, prev_ep2, pattern_i -2, 0, suffixArray, pattern, rank , nOccurrences, memo))
    memo[state] = results
    return results

if __name__ == "__main__":
    text = sys.argv[1]
    pattern = sys.argv[2]
    with open(pattern, 'r') as file:
        pattern = file.read()
    with open(text, 'r') as file:
        text = file.read()

    bwtString , suffixArray = bwt(text)
    rank , nOccurrences = precompute(bwtString)
    #bwtSearch(suffixArray)

    sp , ep = 1, len(bwtString)

    matches = bwtSearch(sp,ep, len(pattern) - 1, 1, suffixArray, pattern, rank, nOccurrences, memo=None )

    distance_wrt_pat = {}
    for pos, distance in matches: 
        pos1 = pos + 1 #1-based index
        if pos1 not in distance_wrt_pat or distance < distance_wrt_pat[pos1]:
            distance_wrt_pat[pos1] = distance

    with open ("output_a1q2.txt", "w") as out_file: 
        for pos in sorted(distance_wrt_pat.keys()):
            out_file.write(f"{pos} {distance_wrt_pat[pos]}\n")
