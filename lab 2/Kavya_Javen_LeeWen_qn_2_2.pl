% --- Knowledge Base ---
monarch(queen_elizabeth).

parent(queen_elizabeth, prince_charles).
parent(queen_elizabeth, princess_ann).
parent(queen_elizabeth, prince_andrew).
parent(queen_elizabeth, prince_edward).

% Birth order facts
older(prince_charles, princess_ann).
older(princess_ann, prince_andrew).
older(prince_andrew, prince_edward).

% --- Utility Rules ---
offspring(X, Parent) :- 
    parent(Parent, X).

% Transitive seniority rule
is_older(X, Y) :- 
    older(X, Y).
is_older(X, Y) :- 
    older(X, Z), 
    is_older(Z, Y).

% --- Modified Succession Rule (New Rule) ---
% An individual precedes another if they share a parent and are older

precedes(X, Y) :-
    offspring(X, Parent),
    offspring(Y, Parent),
    is_older(X, Y).

% --- Sorting Algorithm (Generates the Trace) ---
% This gathers all offspring and sorts them based on the 'precedes' rule
sortedSuccessionList(Monarch, Sorted) :-
    findall(Child, offspring(Child, Monarch), List),
    sort_list(List, Sorted).

sort_list([], []).
sort_list([H|T], Sorted) :-
    sort_list(T, Rest),
    insert(H, Rest, Sorted).

insert(X, [], [X]).
insert(X, [H|T], [X, H|T]) :-
    precedes(X, H). % If X comes before H, put X at the front[cite: 185, 203].
insert(X, [H|T], [H|SortedTail]) :-
    \+ precedes(X, H), % If X does NOT come before H, keep H first and try next[cite: 154, 178].
    insert(X, T, SortedTail).
