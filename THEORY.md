# Mathematical theory of an activity-on-node PERT/CPM network

## 1. Purpose

An activity-on-node network represents each project activity as a vertex and each direct precedence constraint as a directed arc. The mathematical model has four main objectives:

1. construct a directed graph from a predecessor list;
2. verify that the precedence relation is consistent and acyclic;
3. calculate the earliest and latest admissible times for each activity;
4. identify the critical activities and the critical path or paths.

The graph-construction model is based on set theory. The schedule calculation is the classical Critical Path Method (CPM). The same network structure can later be combined with PERT three-point duration estimates.

---

## 2. Activity set and predecessor function

Let the finite set of activities be

\[
\mathcal A=\{a_1,a_2,\ldots,a_n\}.
\]

For each activity \(a\in \mathcal A\), define its set of direct predecessors:

\[
P(a)\subseteq \mathcal A.
\]

The complete project input is therefore

\[
\mathcal P=(\mathcal A,P),
\]

where

\[
P:\mathcal A\longrightarrow 2^{\mathcal A}
\]

is a set-valued function and \(2^{\mathcal A}\) is the power set of \(\mathcal A\).

For example,

\[
P(D)=\{A,B\}
\]

means that activities \(A\) and \(B\) must both finish before activity \(D\) can start.

### Input conditions

Every predecessor must be an existing activity:

\[
\forall a\in \mathcal A,\qquad P(a)\subseteq \mathcal A.
\]

An activity cannot be its own predecessor:

\[
\forall a\in \mathcal A,\qquad a\notin P(a).
\]

Because \(P(a)\) is a set, repeated predecessor names do not create repeated arcs.

---

## 3. Graph construction

The activity-on-node network is the directed graph

\[
G=(V,E),
\]

with

\[
V=\mathcal A
\]

and

\[
E=\{(p,a)\in \mathcal A\times \mathcal A\mid p\in P(a)\}.
\]

Thus,

\[
p\rightarrow a
\quad\Longleftrightarrow\quad
p\in P(a).
\]

The successor set of activity \(a\) is

\[
S(a)=\{b\in \mathcal A\mid a\in P(b)\}.
\]

The initial and final activity sets are

\[
\mathcal A_{\mathrm{start}}=\{a\in \mathcal A\mid P(a)=\varnothing\},
\]

\[
\mathcal A_{\mathrm{finish}}=\{a\in \mathcal A\mid S(a)=\varnothing\}.
\]

A valid network may contain several initial activities and several final activities.

---

## 4. Acyclicity and topological layers

A project network must be a directed acyclic graph (DAG). Define the processed set initially as

\[
Q_0=\varnothing.
\]

At iteration \(k\), define

\[
L_k=\left\{a\in \mathcal A\setminus Q_k\;\middle|\;P(a)\subseteq Q_k\right\}.
\]

The set \(L_k\) contains every unprocessed activity whose predecessors have already been processed. Update

\[
Q_{k+1}=Q_k\cup L_k.
\]

The network is acyclic if and only if the process eventually includes all activities:

\[
G\text{ is a DAG}
\quad\Longleftrightarrow\quad
\exists m\ge 0:\;Q_m=\mathcal A.
\]

A cycle is detected when

\[
L_k=\varnothing
\qquad\text{and}\qquad
Q_k\neq \mathcal A.
\]

The layers form a disjoint partition:

\[
\mathcal A=L_0\mathbin{\dot\cup}L_1\mathbin{\dot\cup}\cdots\mathbin{\dot\cup}L_m.
\]

For every arc \((p,a)\in E\), the predecessor belongs to an earlier layer:

\[
\ell(p)<\ell(a).
\]

These layers express logical precedence. They are not activity start times.

---

## 5. Direct and indirect precedence

The input should normally contain only direct predecessors. Consider

\[
A\rightarrow B\rightarrow C.
\]

The correct direct predecessor sets are

\[
P(A)=\varnothing,\qquad P(B)=\{A\},\qquad P(C)=\{B\}.
\]

Adding \(A\) to \(P(C)\) creates a redundant arc because the relation \(A\prec C\) is already implied by the path through \(B\).

The transitive closure contains all direct and indirect relations. The transitive reduction removes redundant arcs while preserving reachability. For a DAG, the transitive reduction is unique.

---

## 6. Durations and scheduling assumptions

Associate a deterministic duration with each activity:

\[
d:\mathcal A\longrightarrow\mathbb R_{\ge 0}.
\]

The basic CPM model assumes:

- finish-to-start precedence with zero lag;
- activities are not interrupted;
- durations are known and fixed;
- resource limitations are not considered;
- the project starts at time zero.

Under these assumptions, every activity \(a\) receives four main time values:

- \(ES_a\): early start;
- \(EF_a\): early finish;
- \(LS_a\): late start;
- \(LF_a\): late finish.

---

## 7. Forward pass

Activities are processed in a topological order.

### Early start

For an initial activity,

\[
ES_a=0
\qquad\text{if }P(a)=\varnothing.
\]

For every other activity,

\[
ES_a=\max_{p\in P(a)} EF_p.
\]

The maximum is required because activity \(a\) cannot start until all its predecessors have finished.

### Early finish

\[
EF_a=ES_a+d_a.
\]

### Project duration

Let \(\mathcal A_{\mathrm{finish}}\) be the set of final activities. The earliest possible project completion time is

\[
T=\max_{a\in \mathcal A_{\mathrm{finish}}}EF_a.
\]

---

## 8. Backward pass

The backward pass is performed in reverse topological order.

### Late finish

For a final activity,

\[
LF_a=T
\qquad\text{if }S(a)=\varnothing.
\]

For every other activity,

\[
LF_a=\min_{s\in S(a)}LS_s.
\]

The minimum is required because activity \(a\) must finish early enough to avoid delaying any successor.

### Late start

\[
LS_a=LF_a-d_a.
\]

---

## 9. Total float and free float

### Total float

The total float of activity \(a\) is

\[
TF_a=LS_a-ES_a.
\]

Equivalently,

\[
TF_a=LF_a-EF_a.
\]

It measures how much activity \(a\) may be delayed without delaying the planned project completion time.

### Free float

The free float is

\[
FF_a=
\begin{cases}
\displaystyle \min_{s\in S(a)}ES_s-EF_a,&S(a)\neq\varnothing,\\[6pt]
T-EF_a,&S(a)=\varnothing.
\end{cases}
\]

It measures how much the activity can be delayed without delaying the early start of any immediate successor.

Usually,

\[
0\le FF_a\le TF_a.
\]

---

## 10. Critical activities and critical paths

An activity is critical when its total float is zero:

\[
a\text{ is critical}
\quad\Longleftrightarrow\quad
TF_a=0.
\]

However, a set of zero-float activities does not by itself define a continuous critical path. Two critical activities \(u\) and \(v\) form a critical arc when

\[
(u,v)\in E,
\]

\[
TF_u=TF_v=0,
\]

and

\[
EF_u=ES_v.
\]

A critical path is a directed path from an initial activity to a final activity using only critical activities and critical arcs.

If

\[
\pi=(a_1,a_2,\ldots,a_r)
\]

is a critical path, its duration is

\[
D(\pi)=\sum_{i=1}^{r}d_{a_i}=T.
\]

A project may have more than one critical path. In that case, each critical path has total duration \(T\).

---

## 11. Compact algorithm

Given \((\mathcal A,P,d)\):

1. Verify that \(P(a)\subseteq \mathcal A\setminus\{a\}\) for every \(a\in \mathcal A\).
2. Construct
   \[
   E=\{(p,a)\mid p\in P(a)\}.
   \]
3. Apply the set-based topological-layer algorithm.
4. Reject the input if a cycle is detected.
5. In topological order, calculate
   \[
   ES_a=\max_{p\in P(a)}EF_p,
   \qquad
   EF_a=ES_a+d_a,
   \]
   with the empty maximum defined as zero.
6. Set
   \[
   T=\max_{a\in \mathcal A_{\mathrm{finish}}}EF_a.
   \]
7. In reverse topological order, calculate
   \[
   LF_a=\min_{s\in S(a)}LS_s,
   \qquad
   LS_a=LF_a-d_a,
   \]
   with the empty minimum defined as \(T\).
8. Calculate \(TF_a\) and \(FF_a\).
9. Select zero-float activities and tight critical arcs.
10. Enumerate all initial-to-final paths in the resulting critical subgraph.

---

## 12. Relation with PERT duration estimates

The graph and scheduling algorithm do not depend on how activity durations are obtained. In classical PERT, each activity has three estimates:

- optimistic duration \(a_a\);
- most likely duration \(m_a\);
- pessimistic duration \(b_a\).

The traditional PERT expected duration is

\[
\mathbb E[D_a]=\frac{a_a+4m_a+b_a}{6},
\]

and the traditional variance approximation is

\[
\operatorname{Var}(D_a)=\left(\frac{b_a-a_a}{6}\right)^2.
\]

The expected duration can replace \(d_a\) in the CPM calculations. A later extension of the application may also calculate path variance, completion probabilities, and Monte Carlo simulations. The current deterministic network is therefore the correct structural foundation for a more complete PERT application.

---

## 13. Interpretation of the activity node

Each node in the application displays

| Position | Meaning |
|---|---|
| Top left | Activity identifier |
| Top right | Duration \(d\) |
| Middle left | Early start \(ES\) |
| Middle centre | Early finish \(EF\) |
| Bottom left | Late start \(LS\) |
| Bottom centre | Late finish \(LF\) |
| Right column | Total float \(TF\) |

Critical nodes and critical arcs are highlighted in red.

---

## 14. Limitations of the basic model

The basic network does not yet include:

- start-to-start, finish-to-finish, or start-to-finish relations;
- positive or negative lags;
- calendars and non-working periods;
- resource constraints or resource levelling;
- stochastic simulation;
- activity interruption;
- imposed deadlines or target dates.

These features can be added later without changing the fundamental set-theoretic graph representation.
