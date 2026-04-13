% Exercise 2 Question 1
% Old Royal Succession Rule

% Facts
monarch(queen_elizabeth).

offspring(prince_charles, queen_elizabeth).
offspring(princess_ann, queen_elizabeth).
offspring(prince_andrew, queen_elizabeth).
offspring(prince_edward, queen_elizabeth).

male(prince_charles).
male(prince_andrew).
male(prince_edward).

female(princess_ann).

older(prince_charles, princess_ann).
older(princess_ann, prince_andrew).
older(prince_andrew, prince_edward).

% Rules
older_than(X, Y) :-
    older(X, Y).

older_than(X, Y) :-
    older(X, Z),
    older_than(Z, Y).

precedes(X, Y) :-
    offspring(X, M),
    offspring(Y, M),
    X \= Y,
    male(X),
    female(Y).

precedes(X, Y) :-
    offspring(X, M),
    offspring(Y, M),
    X \= Y,
    male(X),
    male(Y),
    older_than(X, Y).

precedes(X, Y) :-
    offspring(X, M),
    offspring(Y, M),
    X \= Y,
    female(X),
    female(Y),
    older_than(X, Y).

sortedSuccessionList(Monarch, Sorted) :-
    findall(Child, offspring(Child, Monarch), List),
    sort_list(List, Sorted).

sort_list([], []).
sort_list([H|T], Sorted) :-
    sort_list(T, Rest),
    insert(H, Rest, Sorted).

insert(X, [], [X]).
insert(X, [H|T], [X, H|T]) :-
    precedes(X, H).
insert(X, [H|T], [H|SortedTail]) :-
    \+ precedes(X, H),
    insert(X, T, SortedTail).

rank_in_succession(X, Rank) :-
    monarch(M),
    sortedSuccessionList(M, Sorted),
    nth1(Rank, Sorted, X).
