grammar Abap;

program: statement+ EOF;

statement
    : reportStatement
    | dataStatement
    | assignmentStatement
    | writeStatement
    | ifStatement
    | whileStatement
    | doStatement
    | performStatement
    | formStatement
    ;

reportStatement: REPORT IDENTIFIER period?;
dataStatement: DATA IDENTIFIER typeClause? initialClause? period?;
assignmentStatement
    : IDENTIFIER EQ expr period?
    | MOVE expr TO IDENTIFIER period?
    | ADD expr TO IDENTIFIER period?
    | SUBTRACT expr FROM IDENTIFIER period?
    ;
writeStatement: WRITE expr period?;
ifStatement: IF condition THEN? statement+ (ELSEIF condition THEN? statement+)* (ELSE statement+)? ENDIF period?;
whileStatement: WHILE condition DO? statement+ ENDWHILE period?;
doStatement: DO (INTEGER | IDENTIFIER)? TIMES? statement+ ENDDO period?;
performStatement: PERFORM IDENTIFIER period?;
formStatement: FORM IDENTIFIER period? statement+ ENDFORM period?;

typeClause: TYPE typeName;
typeName: I_TYPE | STRING_TYPE;
initialClause: VALUE EQ literal;

condition
    : expr comparisonOperator expr
    | expr IS NOT? INITIAL
    | NOT condition
    | condition AND condition
    | condition OR condition
    | '(' condition ')'
    | expr
    ;

expr
    : expr op=('*'|'/') expr
    | expr op=('+'|'-') expr
    | '(' expr ')'
    | literal
    | IDENTIFIER
    ;

literal: INTEGER | STRING | booleanLiteral;
booleanLiteral: TRUE | FALSE;

comparisonOperator: EQ | NEQ | LT | GT | LE | GE;

period: '.';

REPORT: [rR][eE][pP][oO][rR][tT];
DATA: [dD][aA][tT][aA];
TYPE: [tT][yY][pP][eE];
VALUE: [vV][aA][lL][uU][eE];
WRITE: [wW][rR][iI][tT][eE];
IF: [iI][fF];
THEN: [tT][hH][eE][nN];
ENDIF: [eE][nN][dD][iI][fF];
ELSE: [eE][lL][sS][eE];
ELSEIF: [eE][lL][sS][eE][iI][fF];
WHILE: [wW][hH][iI][lL][eE];
DO: [dD][oO];
ENDWHILE: [eE][nN][dD][wW][hH][iI][lL][eE];
ENDDO: [eE][nN][dD][dD][oO];
PERFORM: [pP][eE][rR][fF][oO][rR][mM];
FORM: [fF][oO][rR][mM];
ENDFORM: [eE][nN][dD][fF][oO][rR][mM];
MOVE: [mM][oO][vV][eE];
ADD: [aA][dD][dD];
SUBTRACT: [sS][uU][bB][tT][rR][aA][cC][tT];
FROM: [fF][rR][oO][mM];
TO: [tT][oO];
TIMES: [tT][iI][mM][eE][sS];
INITIAL: [iI][nN][iI][tT][iI][aA][lL];
IS: [iI][sS];
NOT: [nN][oO][tT];
AND: [aA][nN][dD];
OR: [oO][rR];
TRUE: [tT][rR][uU][eE];
FALSE: [fF][aA][lL][sS][eE];
I_TYPE: [iI];
STRING_TYPE: [sS][tT][rR][iI][nN][gG];
EQ: '=';
NEQ: '<>';
LT: '<';
GT: '>';
LE: '<=';
GE: '>=';
INTEGER: [0-9]+;
STRING: '\'' (~['\r\n])* '\'';
IDENTIFIER: [a-zA-Z_] [a-zA-Z0-9_]*;

WS: [ \t\r\n]+ -> skip;
COMMENT: '"' ~['\r\n]* -> skip;
