% FACTS
competitor(sumsum, appy).
developed(sumsum, galactica_s3).
stolen(stevey, galactica_s3).
boss(stevey, appy).
smartphone_technology(galactica_s3).

% RULES
rival(X, Y) :-
    competitor(X, Y).

business(X) :-
    smartphone_technology(X).

unethical(X) :-
    boss(X, Company),
    rival(Competitor, Company),
    developed(Competitor, Technology),
    business(Technology),
    stolen(X, Technology).

























