# WeekA Homework

By Deng Yufan.

## 1. Relational Database and SQL

### a.

(5, 101, 90): Not accepted, since valid students are in [1, 4].

(1, 999, 85): Not accepted, since valid courses are in [101, 104].

(2, 102, 105): Not accepted, since valid grades are in [0, 100].

(1, 101, 80): Not accepted, since there is already a data (1, 101, 90) in enrollment.

(4, 103, 92): Accepted.

### b.

#### i.

```SQL
SELECT s.name
FROM Student s
WHERE s.major = 'CS';
```

#### ii.

```SQL
SELECT DISTINCT s.name
FROM Student s
JOIN Enrollment e
  ON s.sid = e.sid
JOIN Course c
  ON e.cid = c.cid
WHERE c.title = 'Database';
```

#### iii.

```SQL
SELECT c.title
FROM Course c
WHERE NOT EXISTS (
  SELECT *
  FROM Enrollment e
  WHERE e.cid = c.cid
);
```

#### iv.

```SQL
SELECT c.cid, c.title, AVG(e.grade)
FROM Course c
JOIN Enrollment e
  ON c.cid = e.cid
GROUP BY c.cid, c.title;
```

#### v.

```SQL
SELECT s.name
FROM Student s
JOIN Enrollment e
  ON s.sid = e.sid
GROUP BY s.sid, s.name
HAVING COUNT(*) >= 2;
```

#### vi.

```SQL
SELECT s.name
FROM Student s
JOIN Enrollment e
  ON s.sid = e.sid
GROUP BY s.sid, s.name
HAVING AVG(e.grade) > (
  SELECT AVG(e2.grade)
  FROM Enrollment e2
);
```

## 2. Relational Algebra and Query Optimization

### a.

$$
\pi_{E.ename}(\sigma_{D.dname='Toy'}(Emp \bowtie_{E.did = D.did} Dept))
$$

### b.

```
Projection(E.ename)
|
Join(E.did = D.did)
|-- Emp E
`-- Selection(D.dname = 'Toy')
    `-- Dept D
```

### c.

Plan | Operation | Number of tuples
:---: | :---: | :---:
A | Cartesian product | 5000000
A | Join condition | 10000
A | Selection | 20
B | Selection | 1
B | Join | 20

### d.

#### i.

50 + 50 * 1000 = 50050.

#### ii.

1000 + 1000 * 50 = 51000.

#### iii.

SELECTION: 50.
JOIN: 1 + 1 * 1000 = 1001.

Total: 1051.

#### iv.

50050/1051 $\approx$ 47.62.

So cost become 1/47.62x $\approx$ 0.02x.

## 3. Transactions and Concurrency Control

### a.

$S_1$: $T_1 \to T_3$, $T_2 \to T_3$. Conflict serializable. Serial order: $T_1, T_2, T_3$ or $T_2, T_1, T_3$.

$S_2$: $T_1 \to T_2$, $T_2 \to T_1$. Not conflict serializable. A cycle: $T_1 \to T_2 \to T_1$.

$S_3$: $T_1 \to T_3$, $T_2 \to T_1$, $T_3 \to T_2$. Not conflict serializable. A cycle: $T_1 \to T_3 \to T_2 \to T_1$.

### b.

#### i.

Wait-graph: $T_1 \to T_3$, $T_2 \to T_3$, $T_3 \to T_1$, $T_3 \to T_2$.

There is a deadlock, all cycles are $T_1 \to T_3 \to T_1$ and $T_2 \to T_3 \to T_2$.

#### ii.

When abort $T_1$, new wait-graph is $T_2 \to T_3$, $T_3 \to T_2$. So there is still a cycle $T_2 \to T_3 \to T_2$. The fix is not sufficient.

If we abort $T_3$ instead, new wait-graph is empty, so there is no deadlock.

#### iii.

Suppose acquire $S(B)$ need to acquire $S(A)$ first; acquire $X(B)$ need to acquire $X(A)$ first.

Since $T_3$ currenctly held $X(B)$, it must hold $X(A)$ currenctly. So it won't requese $X(A)$ in this example. And there will be no deadlock.

## Declaration of AI Use

I used AI to translate part of words and learn grammar of SQL.
