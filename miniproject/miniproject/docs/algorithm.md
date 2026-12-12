# Timetable Constraint Optimization Algorithm

## Problem Formulation
Given:
- Days $D = \{d_1, d_2, \dots, d_{|D|}\}$ and Periods $P = \{1, 2, \dots, |P|\}$
- Offerings $O = \{o_1, o_2, \dots, o_{|O|}\}$, where offering $o$ has:
  - Subject $s(o)$ with required weekly hours $H(o)$
  - Lab indicator $L(o) \in \{0, 1\}$ with consecutive duration $C(o)$
  - Assigned faculty $f(o)$
  - Enrolled classes $K(o) \subseteq C$
- Rooms $R = \{r_1, r_2, \dots, r_{|R|}\}$ with room types and capacity $Cap(r)$
- Fixed / Frozen periods $F = \{(d_i, p_i, c_i, r_i, \text{locked}=1)\}$
- Faculty Availability matrix $A_{f}(d, p) \in \{0, 1\}$ and Preference matrix $Pref_{f}(d, p) \in \{0, 1\}$

---

## Decision Variables
$$x_{o, d, p, r} \in \{0, 1\} \quad \forall o \in O, d \in D, p \in P, r \in R(o)$$
where $R(o) \subseteq R$ is the filtered subset of rooms compatible in room type and capacity with offering $o$.

---

## Mathematical Hard Constraints

### 1. Fixed Period Invariance (Hard Rule #1)
For every locked period $(d, p) \in F$ with class $c \in K(o)$:
$$\sum_{r \in R(o)} x_{o, d, p, r} = 0 \quad \forall o \text{ where } o \text{ is not the pre-assigned fixed offering}$$

### 2. Exact Weekly Hours
$$\sum_{d \in D} \sum_{p \in P} \sum_{r \in R(o)} x_{o, d, p, r} = H(o) \quad \forall o \in O$$

### 3. Student Group / Class Exclusivity & NEP 2020 Multi-Enrollment
For each class $c \in C$, day $d \in D$, period $p \in P$:
$$\sum_{o \in O \mid c \in K(o)} \sum_{r \in R(o)} x_{o, d, p, r} \le 1$$

### 4. Faculty Single Booking & Availability
For each faculty member $f \in F_{fac}$, day $d \in D$, period $p \in P$:
$$\sum_{o \in O \mid f(o) = f} \sum_{r \in R(o)} x_{o, d, p, r} \le A_f(d, p)$$

### 5. Room Single Booking & Availability
For each room $r \in R$, day $d \in D$, period $p \in P$:
$$\sum_{o \in O \mid r \in R(o)} x_{o, d, p, r} \le A_r(d, p)$$

### 6. Faculty Daily Load Limit
For each faculty member $f \in F_{fac}$, day $d \in D$:
$$\sum_{p \in P} \sum_{o \in O \mid f(o) = f} \sum_{r \in R(o)} x_{o, d, p, r} \le \text{MaxDailyLoad}(f)$$

### 7. Consecutive Multi-Period Laboratory Block
If $L(o) = 1$ and $C(o) = 2$:
$$x_{o, d, p, r} = x_{o, d, p+1, r} \quad \forall d \in D, p \in \{1, 3, 5, 7\}, r \in R(o)$$

---

## Soft Constraint Objective Function
$$\text{Maximize} \quad Z = w_1 \sum_{(o, d, p, r)} Pref_{f(o)}(d, p) \cdot x_{o, d, p, r} + w_2 \sum_{(o, d, p, r) \mid p \le 3} x_{o, d, p, r} - \text{Penalties}(\text{Gaps})$$
