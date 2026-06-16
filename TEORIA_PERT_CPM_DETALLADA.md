# Teoría detallada de redes PERT/CPM con actividades en los nodos

## 1. Objetivo del modelo

Una red de proyecto representa las relaciones de precedencia entre las actividades necesarias para completar un trabajo. En una red de **actividades en los nodos**, también denominada *Activity on Node* o AON:

- cada actividad se representa mediante un nodo;
- cada relación de precedencia directa se representa mediante una flecha;
- una flecha que va de la actividad \(A\) a la actividad \(B\) significa que \(A\) debe terminar antes de que \(B\) pueda comenzar.

El modelo desarrollado en esta aplicación tiene cuatro objetivos principales:

1. construir el grafo a partir de una tabla de actividades y predecesoras;
2. comprobar que las relaciones introducidas forman una red válida y sin ciclos;
3. calcular los tiempos tempranos y tardíos de cada actividad;
4. identificar las actividades críticas y el camino crítico, o los caminos críticos si existe más de uno.

La construcción del grafo se expresa mediante teoría de conjuntos. Los cálculos temporales corresponden al método del camino crítico, CPM. Posteriormente, la misma estructura puede emplearse con duraciones estimadas mediante los tres valores clásicos de PERT.

> **Observación terminológica.** Cuando las duraciones son fijas, el cálculo temporal es estrictamente un cálculo CPM. Cuando las duraciones se obtienen a partir de estimaciones optimista, más probable y pesimista, se incorpora la parte probabilística de PERT. En ambos casos, la estructura de precedencias y los recorridos hacia delante y hacia atrás son esencialmente los mismos.

---

## 2. Símbolos básicos de teoría de conjuntos

Antes de formular el algoritmo, conviene aclarar los símbolos que aparecen en las expresiones matemáticas.

### 2.1. Pertenencia: \(\in\)

La expresión

\[
a\in \mathcal A
\]

se lee:

> “\(a\) pertenece al conjunto \(\mathcal A\)”

Significa que \(a\) es uno de los elementos de \(\mathcal A\).

Por ejemplo, si

\[
\mathcal A=\{A,B,C,D\},
\]

entonces

\[
B\in \mathcal A.
\]

La expresión contraria es

\[
a\notin \mathcal A,
\]

que se lee:

> “\(a\) no pertenece al conjunto \(\mathcal A\)”.

### 2.2. Subconjunto: \(\subseteq\)

La expresión

\[
X\subseteq Y
\]

se lee:

> “\(X\) es subconjunto de \(Y\)”

Significa que **todos los elementos de \(X\) también pertenecen a \(Y\)**.

Por ejemplo,

\[
\{A,B\}\subseteq\{A,B,C,D\}.
\]

En el algoritmo de precedencias, la condición

\[
P(a)\subseteq Q_k
\]

significa que todos los predecesores de la actividad \(a\) ya se encuentran dentro del conjunto de actividades procesadas \(Q_k\).

### 2.3. Conjunto vacío: \(\varnothing\)

El símbolo

\[
\varnothing
\]

representa el conjunto que no contiene ningún elemento.

Por ejemplo,

\[
P(A)=\varnothing
\]

significa que la actividad \(A\) no tiene predecesoras y, por tanto, puede comenzar al inicio del proyecto.

### 2.4. Diferencia de conjuntos: \(\setminus\)

La expresión

\[
\mathcal A\setminus Q_k
\]

se lee:

> “\(\mathcal A\) menos \(Q_k\)”

También puede leerse como:

> “la diferencia entre los conjuntos \(\mathcal A\) y \(Q_k\)”.

Se define mediante

\[
\mathcal A\setminus Q_k=\{a\in \mathcal A\mid a\notin Q_k\}.
\]

Es decir, contiene los elementos que pertenecen a \(\mathcal A\), pero no pertenecen a \(Q_k\).

En el algoritmo, \(\mathcal A\) es el conjunto de todas las actividades y \(Q_k\) es el conjunto de actividades que ya se han procesado. Por tanto,

\[
\mathcal A\setminus Q_k
\]

es el conjunto de actividades que todavía están pendientes de procesar.

### 2.5. “Tal que”: \(\mid\)

En una definición de conjunto, el símbolo

\[
\mid
\]

se lee:

> “tal que”

Por ejemplo,

\[
\{a\in \mathcal A\mid P(a)=\varnothing\}
\]

se lee:

> “el conjunto de las actividades \(a\) que pertenecen a \(\mathcal A\), tales que su conjunto de predecesoras es vacío”.

Esta expresión describe el conjunto de actividades iniciales.

### 2.6. Unión: \(\cup\)

La expresión

\[
X\cup Y
\]

representa la unión de los conjuntos \(X\) e \(Y\): contiene todos los elementos que pertenecen a uno de ellos o a ambos.

Por ejemplo,

\[
\{A,B\}\cup\{B,C\}=\{A,B,C\}.
\]

En el algoritmo se utiliza la expresión

\[
Q_{k+1}=Q_k\cup L_k,
\]

que significa que el nuevo conjunto de actividades procesadas se obtiene añadiendo a \(Q_k\) las actividades de la capa \(L_k\).

### 2.7. Producto cartesiano: \(\mathcal A\times \mathcal A\)

La expresión

\[
\mathcal A\times \mathcal A
\]

es el conjunto de todos los pares ordenados que pueden formarse con elementos de \(\mathcal A\):

\[
\mathcal A\times \mathcal A=\{(x,y)\mid x\in \mathcal A,\ y\in \mathcal A\}.
\]

Si

\[
\mathcal A=\{A,B\},
\]

entonces

\[
\mathcal A\times \mathcal A=\{(A,A),(A,B),(B,A),(B,B)\}.
\]

Los pares ordenados se utilizan para representar las flechas del grafo. El par \((A,B)\) representa una flecha dirigida desde \(A\) hasta \(B\).

### 2.8. Cuantificador universal: \(\forall\)

La expresión

\[
\forall a\in \mathcal A
\]

se lee:

> “para toda actividad \(a\) perteneciente a \(A\)”

Por ejemplo,

\[
\forall a\in \mathcal A,\qquad a\notin P(a)
\]

significa que ninguna actividad puede aparecer como predecesora de sí misma.

### 2.9. Cuantificador existencial: \(\exists\)

La expresión

\[
\exists m\geq 0
\]

se lee:

> “existe algún número entero \(m\), mayor o igual que cero”.

Se utiliza para afirmar que, después de un número finito de iteraciones, todas las actividades han sido procesadas.

### 2.10. Máximo y mínimo

La expresión

\[
\max_{p\in P(a)} EF_p
\]

se lee:

> “el máximo de los finales tempranos \(EF_p\), para todas las actividades \(p\) que pertenecen al conjunto de predecesoras de \(a\)”.

La expresión

\[
\min_{s\in S(a)} LS_s
\]

se lee:

> “el mínimo de los inicios tardíos \(LS_s\), para todas las actividades \(s\) que pertenecen al conjunto de sucesoras de \(a\)”.

El máximo se usa en el recorrido hacia delante porque una actividad debe esperar a que terminen **todas** sus predecesoras. El mínimo se usa en el recorrido hacia atrás porque una actividad debe terminar a tiempo para no retrasar **ninguna** de sus sucesoras.

---

## 3. Conjunto de actividades y función de predecesoras

Sea el conjunto finito de actividades del proyecto

\[
\mathcal A=\{a_1,a_2,\ldots,a_n\}.
\]

Esta expresión se lee:

> “\(\mathcal A\) es el conjunto formado por las actividades \(a_1,a_2,\ldots,a_n\)”.

En un proyecto concreto podría ser

\[
\mathcal A=\{A,B,C,D,E,F,G,H\}.
\]

Para cada actividad \(a\in \mathcal A\), se define su conjunto de predecesoras directas:

\[
P(a)\subseteq \mathcal A.
\]

La letra \(P\) procede de *predecessors*. La expresión indica que \(P(a)\) es un conjunto cuyos elementos son actividades del proyecto.

Por ejemplo,

\[
P(D)=\{B,C\}
\]

se lee:

> “el conjunto de predecesoras de la actividad \(D\) está formado por las actividades \(B\) y \(C\)”.

Su significado práctico es que \(D\) no puede comenzar hasta que hayan terminado tanto \(B\) como \(C\).

La información completa de precedencias puede considerarse una función

\[
P:\mathcal A\longrightarrow 2^{\mathcal A}.
\]

Aquí, \(2^{\mathcal A}\) representa el conjunto de todos los subconjuntos posibles de \(\mathcal A\), denominado conjunto potencia. La función \(P\) toma una actividad como entrada y devuelve un conjunto de actividades como salida.

Por ejemplo:

\[
P(A)=\varnothing,
\qquad
P(B)=\{A\},
\qquad
P(C)=\{A\},
\qquad
P(D)=\{B,C\}.
\]

---

## 4. Condiciones de validez de los datos de entrada

Antes de construir el grafo deben comprobarse varias condiciones.

### 4.1. Todos los nombres deben ser únicos

Cada actividad debe tener un identificador diferente. No pueden existir dos filas distintas llamadas \(A\), porque el modelo no podría distinguirlas.

### 4.2. Toda predecesora debe existir

Debe cumplirse

\[
\forall a\in \mathcal A,\qquad P(a)\subseteq \mathcal A.
\]

Se lee:

> “para toda actividad \(a\) del proyecto, todas las actividades incluidas en su conjunto de predecesoras deben pertenecer al conjunto de actividades \(\mathcal A\)”.

Si se introduce

\[
P(D)=\{B,X\}
\]

y \(X\notin \mathcal A\), la entrada es incorrecta porque se hace referencia a una actividad inexistente.

### 4.3. Una actividad no puede precederse a sí misma

Debe cumplirse

\[
\forall a\in \mathcal A,\qquad a\notin P(a).
\]

Por ejemplo, no sería válido escribir

\[
P(C)=\{A,C\}.
\]

Esto crearía una dependencia inmediata de \(C\) respecto de sí misma.

### 4.4. Las duraciones deben ser no negativas

Se define una función de duración

\[
d:\mathcal A\longrightarrow\mathbb{R}_{\geq 0},
\]

donde \(\mathbb{R}_{\geq 0}\) es el conjunto de los números reales mayores o iguales que cero.

Para cada actividad \(a\), su duración es

\[
d_a=d(a)\geq 0.
\]

Una duración cero es matemáticamente posible y puede representar un hito, aunque normalmente las actividades de trabajo tienen duración positiva.

### 4.5. La red no puede contener ciclos

No puede existir una secuencia como

\[
A\rightarrow B\rightarrow C\rightarrow A.
\]

En ese caso, \(A\) necesitaría que terminase \(C\), \(C\) necesitaría que terminase \(B\), y \(B\) necesitaría que terminase \(A\). Ninguna de las tres podría comenzar.

---

## 5. Construcción del grafo de actividades en los nodos

El grafo dirigido se define como

\[
G=(V,E),
\]

donde:

- \(V\) es el conjunto de vértices o nodos;
- \(E\) es el conjunto de arcos o flechas dirigidas.

En una red AON, cada nodo es una actividad, por lo que

\[
V=\mathcal A.
\]

El conjunto de arcos se define mediante

\[
E=\{(p,a)\in \mathcal A\times \mathcal A\mid p\in P(a)\}.
\]

La fórmula se lee paso a paso así:

> “\(E\) es el conjunto de pares ordenados \((p,a)\) pertenecientes a \(\mathcal A\times \mathcal A\), tales que \(p\) pertenece al conjunto de predecesoras de \(a\)”.

Su significado es sencillo: se dibuja una flecha desde \(p\) hasta \(a\) exactamente cuando \(p\) figura como predecesora de \(a\).

Por tanto,

\[
p\rightarrow a
\quad\Longleftrightarrow\quad
p\in P(a).
\]

El símbolo \(\Longleftrightarrow\) se lee “si y solo si”. Así, la expresión anterior significa:

> “existe una flecha desde \(p\) hasta \(a\) si y solo si \(p\) es una predecesora directa de \(a\)”.

### Ejemplo

Si

\[
P(B)=\{A\},
\qquad
P(C)=\{A\},
\qquad
P(D)=\{B,C\},
\]

entonces los arcos correspondientes son

\[
(A,B),\ (A,C),\ (B,D),\ (C,D).
\]

La representación gráfica es:

```text
      ┌──→ B ──┐
A ────┤        ├──→ D
      └──→ C ──┘
```

---

## 6. Conjunto de sucesoras

Además del conjunto de predecesoras, resulta útil definir el conjunto de sucesoras de una actividad.

\[
S(a)=\{b\in \mathcal A\mid a\in P(b)\}.
\]

Se lee:

> “\(S(a)\) es el conjunto de actividades \(b\) pertenecientes a \(\mathcal A\), tales que \(a\) pertenece al conjunto de predecesoras de \(b\)”.

En términos prácticos, \(S(a)\) contiene las actividades que dependen directamente de \(a\).

Si

\[
P(D)=\{B,C\}
\qquad\text{y}\qquad
P(E)=\{B\},
\]

entonces

\[
S(B)=\{D,E\}.
\]

La función de predecesoras se utiliza principalmente en el recorrido hacia delante. La función de sucesoras se utiliza principalmente en el recorrido hacia atrás.

---

## 7. Actividades iniciales y finales

### 7.1. Actividades iniciales

El conjunto de actividades iniciales es

\[
\mathcal A_{\mathrm{inicio}}=\{a\in \mathcal A\mid P(a)=\varnothing\}.
\]

Se lee:

> “el conjunto de actividades iniciales contiene las actividades \(a\) pertenecientes a \(\mathcal A\), tales que su conjunto de predecesoras es vacío”.

Estas actividades pueden comenzar en el instante cero.

### 7.2. Actividades finales

El conjunto de actividades finales es

\[
\mathcal A_{\mathrm{fin}}=\{a\in \mathcal A\mid S(a)=\varnothing\}.
\]

Se lee:

> “el conjunto de actividades finales contiene las actividades \(a\) pertenecientes a \(\mathcal A\), tales que su conjunto de sucesoras es vacío”.

Una red puede tener varias actividades iniciales y varias finales. Si se desea una única entrada y una única salida, pueden añadirse nodos ficticios de duración cero:

- un nodo de inicio \(s\), conectado con todas las actividades iniciales;
- un nodo de fin \(t\), conectado desde todas las actividades finales.

---

## 8. Red acíclica y orden topológico

Una red de proyecto válida debe ser un **grafo dirigido acíclico**, abreviado DAG. Esto significa que las flechas tienen dirección y que no existe ningún camino que permita volver al nodo de partida.

Para verificarlo y ordenar las actividades, se emplea un algoritmo basado en conjuntos.

### 8.1. Conjunto de actividades procesadas

Al principio no se ha procesado ninguna actividad:

\[
Q_0=\varnothing.
\]

La letra \(Q\) representa el conjunto acumulado de actividades que ya han sido colocadas en alguna capa.

### 8.2. Definición de una capa

En la iteración \(k\), se define

\[
L_k=
\left\{
 a\in \mathcal A\setminus Q_k
 \;\middle|\;
 P(a)\subseteq Q_k
\right\}.
\]

La fórmula se lee:

> “\(L_k\) es el conjunto de actividades \(a\) que pertenecen a \(\mathcal A\) pero no pertenecen todavía a \(Q_k\), tales que todos los predecesores de \(a\) están incluidos en \(Q_k\)”.

Cada parte tiene una función concreta:

- \(a\in \mathcal A\): \(a\) debe ser una actividad del proyecto;
- \(\mathcal A\setminus Q_k\): la actividad no debe haber sido procesada antes;
- \(P(a)\subseteq Q_k\): todas sus predecesoras deben estar ya procesadas.

Por tanto, \(L_k\) contiene las actividades que están disponibles para ser incorporadas en esa etapa lógica.

### 8.3. Actualización del conjunto procesado

Después de obtener la capa \(L_k\), se actualiza

\[
Q_{k+1}=Q_k\cup L_k.
\]

Se lee:

> “el conjunto procesado de la siguiente iteración es la unión del conjunto procesado actual y la nueva capa”.

### 8.4. Condición de éxito

El proceso termina correctamente cuando

\[
Q_m=\mathcal A
\]

para alguna iteración \(m\). Esto significa que todas las actividades han podido ordenarse.

Formalmente,

\[
G\text{ es un DAG}
\quad\Longleftrightarrow\quad
\exists m\geq 0:\ Q_m=\mathcal A.
\]

Se lee:

> “el grafo \(G\) es acíclico si y solo si existe alguna iteración \(m\) en la que el conjunto de actividades procesadas coincide con el conjunto de todas las actividades”.

### 8.5. Detección de un ciclo

Existe un problema cuando

\[
L_k=\varnothing
\qquad\text{y}\qquad
Q_k\neq \mathcal A.
\]

Esto significa que:

- todavía quedan actividades sin procesar;
- pero ninguna de ellas tiene todas sus predecesoras procesadas.

La causa es que las actividades restantes están atrapadas en uno o varios ciclos de dependencia.

---

## 9. Ejemplo detallado de construcción por capas

Considérese el siguiente proyecto:

| Actividad | Duración | Predecesoras |
|---|---:|---|
| A | 4 | — |
| B | 3 | A |
| C | 5 | A |
| D | 2 | B, C |
| E | 6 | B |
| F | 4 | D, E |
| G | 3 | C |
| H | 2 | F, G |

El conjunto de actividades es

\[
\mathcal A=\{A,B,C,D,E,F,G,H\}.
\]

Los conjuntos de predecesoras son

\[
\begin{aligned}
P(A)&=\varnothing,\\
P(B)&=\{A\},\\
P(C)&=\{A\},\\
P(D)&=\{B,C\},\\
P(E)&=\{B\},\\
P(F)&=\{D,E\},\\
P(G)&=\{C\},\\
P(H)&=\{F,G\}.
\end{aligned}
\]

### Iteración 0

Inicialmente,

\[
Q_0=\varnothing.
\]

Buscamos actividades no procesadas cuyo conjunto de predecesoras esté incluido en el conjunto vacío. La única actividad sin predecesoras es \(A\):

\[
L_0=\{A\}.
\]

Actualizamos:

\[
Q_1=Q_0\cup L_0=\varnothing\cup\{A\}=\{A\}.
\]

### Iteración 1

Ahora ya se ha procesado \(A\). Las actividades \(B\) y \(C\) tienen como única predecesora a \(A\):

\[
P(B)=\{A\}\subseteq Q_1,
\qquad
P(C)=\{A\}\subseteq Q_1.
\]

Por tanto,

\[
L_1=\{B,C\}.
\]

Y

\[
Q_2=Q_1\cup L_1=\{A,B,C\}.
\]

### Iteración 2

Con \(A\), \(B\) y \(C\) procesadas:

- \(D\) puede incorporarse porque \(P(D)=\{B,C\}\subseteq Q_2\);
- \(E\) puede incorporarse porque \(P(E)=\{B\}\subseteq Q_2\);
- \(G\) puede incorporarse porque \(P(G)=\{C\}\subseteq Q_2\).

Por tanto,

\[
L_2=\{D,E,G\}.
\]

Y

\[
Q_3=\{A,B,C,D,E,G\}.
\]

### Iteración 3

La actividad \(F\) tiene como predecesoras a \(D\) y \(E\), que ya están procesadas:

\[
L_3=\{F\}.
\]

Entonces

\[
Q_4=\{A,B,C,D,E,F,G\}.
\]

### Iteración 4

La actividad \(H\) depende de \(F\) y \(G\), que ya están procesadas:

\[
L_4=\{H\}.
\]

Finalmente,

\[
Q_5=\mathcal A.
\]

Por tanto, la red no contiene ciclos. Las capas topológicas son

\[
L_0=\{A\},
\quad
L_1=\{B,C\},
\quad
L_2=\{D,E,G\},
\quad
L_3=\{F\},
\quad
L_4=\{H\}.
\]

Estas capas indican una posición lógica en el grafo. **No representan necesariamente los instantes de comienzo de las actividades.** Dos actividades de la misma capa pueden tener tiempos tempranos diferentes si sus predecesoras terminan en instantes diferentes.

---

## 10. Precedencias directas, indirectas y arcos redundantes

La tabla de entrada debería contener normalmente solo las predecesoras **directas**.

Considérese

\[
A\rightarrow B\rightarrow C.
\]

Las predecesoras directas correctas son

\[
P(A)=\varnothing,
\qquad
P(B)=\{A\},
\qquad
P(C)=\{B\}.
\]

La actividad \(A\) es también una predecesora indirecta de \(C\), porque existe un camino desde \(A\) hasta \(C\). Sin embargo, no es necesario añadir la flecha directa \(A\rightarrow C\).

Si se introduce

\[
P(C)=\{A,B\},
\]

la flecha \(A\rightarrow C\) es redundante: no cambia el orden lógico del proyecto porque \(A\) ya precede a \(C\) a través de \(B\).

La **clausura transitiva** incorpora todas las relaciones directas e indirectas. La **reducción transitiva** elimina las flechas redundantes manteniendo exactamente las mismas relaciones de alcanzabilidad. En un DAG, la reducción transitiva es única.

La aplicación puede realizar esta reducción de forma opcional para producir un gráfico más limpio y fácil de leer.

---

## 11. Hipótesis temporales del modelo básico

Los cálculos siguientes se apoyan en estas hipótesis:

- las relaciones son de tipo fin-a-inicio;
- no existen desfases positivos o negativos entre actividades;
- las actividades no se interrumpen una vez iniciadas;
- las duraciones son conocidas y fijas durante el cálculo;
- no se consideran restricciones de recursos;
- el proyecto comienza en el instante cero;
- todas las actividades necesarias están incluidas en la red.

Para cada actividad \(a\), se calculan cuatro tiempos principales:

- \(ES_a\): inicio temprano, *Early Start*;
- \(EF_a\): final temprano, *Early Finish*;
- \(LS_a\): inicio tardío, *Late Start*;
- \(LF_a\): final tardío, *Late Finish*.

Los tiempos tempranos se obtienen mediante un recorrido hacia delante. Los tiempos tardíos se obtienen mediante un recorrido hacia atrás.

---

## 12. Recorrido hacia delante: tiempos tempranos

El recorrido hacia delante determina cuándo puede comenzar y terminar cada actividad lo antes posible, respetando todas las precedencias.

Las actividades se procesan siguiendo un orden topológico.

### 12.1. Inicio temprano de una actividad inicial

Si una actividad no tiene predecesoras,

\[
P(a)=\varnothing,
\]

entonces

\[
ES_a=0.
\]

Se lee:

> “el inicio temprano de la actividad \(a\) es cero”.

Esto se debe a que ninguna actividad anterior impide su comienzo.

### 12.2. Inicio temprano de una actividad no inicial

Si la actividad tiene una o más predecesoras,

\[
ES_a=\max_{p\in P(a)} EF_p.
\]

Se lee:

> “el inicio temprano de \(a\) es el mayor de los finales tempranos de sus predecesoras”.

Se toma el máximo porque todas las predecesoras deben haber terminado. Aunque algunas terminen antes, la actividad debe esperar a la que termine más tarde.

### 12.3. Final temprano

Una vez conocido el inicio temprano,

\[
EF_a=ES_a+d_a.
\]

Se lee:

> “el final temprano de la actividad \(a\) es su inicio temprano más su duración”.

### 12.4. Ejemplo del recorrido hacia delante

Para la actividad \(A\):

\[
ES_A=0,
\qquad
EF_A=0+4=4.
\]

Para \(B\), cuya única predecesora es \(A\):

\[
ES_B=EF_A=4,
\qquad
EF_B=4+3=7.
\]

Para \(C\):

\[
ES_C=EF_A=4,
\qquad
EF_C=4+5=9.
\]

La actividad \(D\) depende de \(B\) y \(C\). Sus finales tempranos son 7 y 9:

\[
ES_D=\max(EF_B,EF_C)=\max(7,9)=9.
\]

Por tanto,

\[
EF_D=9+2=11.
\]

La actividad \(E\) depende de \(B\):

\[
ES_E=EF_B=7,
\qquad
EF_E=7+6=13.
\]

La actividad \(G\) depende de \(C\):

\[
ES_G=EF_C=9,
\qquad
EF_G=9+3=12.
\]

La actividad \(F\) depende de \(D\) y \(E\):

\[
ES_F=\max(EF_D,EF_E)=\max(11,13)=13,
\]

\[
EF_F=13+4=17.
\]

Finalmente, \(H\) depende de \(F\) y \(G\):

\[
ES_H=\max(EF_F,EF_G)=\max(17,12)=17,
\]

\[
EF_H=17+2=19.
\]

---

## 13. Duración mínima del proyecto

Sea \(\mathcal A_{\mathrm{fin}}\) el conjunto de actividades finales. La duración mínima del proyecto es

\[
T=\max_{a\in \mathcal A_{\mathrm{fin}}}EF_a.
\]

Se lee:

> “la duración del proyecto es el máximo de los finales tempranos de todas las actividades finales”.

Si solo existe una actividad final \(H\), entonces

\[
T=EF_H=19.
\]

Si existieran varias actividades finales, el proyecto no podría considerarse terminado hasta que todas hubieran finalizado; por ello se tomaría el mayor de sus finales tempranos.

---

## 14. Recorrido hacia atrás: tiempos tardíos

El recorrido hacia atrás determina lo tarde que puede comenzar y terminar cada actividad sin retrasar la duración mínima del proyecto \(T\).

Las actividades se procesan en orden topológico inverso, comenzando por las actividades finales.

### 14.1. Final tardío de una actividad final

Para una actividad final,

\[
LF_a=T.
\]

Se lee:

> “el final tardío de una actividad final es igual a la duración del proyecto”.

En el ejemplo,

\[
LF_H=19.
\]

### 14.2. Inicio tardío

Una vez conocido el final tardío,

\[
LS_a=LF_a-d_a.
\]

Se lee:

> “el inicio tardío de la actividad \(a\) es su final tardío menos su duración”.

Para \(H\):

\[
LS_H=19-2=17.
\]

### 14.3. Final tardío de una actividad no final

Si la actividad tiene una o más sucesoras,

\[
LF_a=\min_{s\in S(a)}LS_s.
\]

Se lee:

> “el final tardío de \(a\) es el menor de los inicios tardíos de sus sucesoras”.

Se toma el mínimo porque la actividad debe terminar suficientemente pronto para no retrasar a ninguna de sus sucesoras. La sucesora con el inicio tardío más pequeño impone la restricción más exigente.

### 14.4. Ejemplo del recorrido hacia atrás

Como \(H\) es la actividad final:

\[
LF_H=19,
\qquad
LS_H=19-2=17.
\]

Las actividades \(F\) y \(G\) tienen como sucesora a \(H\):

\[
LF_F=LS_H=17,
\qquad
LS_F=17-4=13,
\]

\[
LF_G=LS_H=17,
\qquad
LS_G=17-3=14.
\]

Las actividades \(D\) y \(E\) tienen como sucesora a \(F\):

\[
LF_D=LS_F=13,
\qquad
LS_D=13-2=11,
\]

\[
LF_E=LS_F=13,
\qquad
LS_E=13-6=7.
\]

La actividad \(C\) tiene dos sucesoras, \(D\) y \(G\). Sus inicios tardíos son 11 y 14:

\[
LF_C=\min(LS_D,LS_G)=\min(11,14)=11.
\]

Por tanto,

\[
LS_C=11-5=6.
\]

La actividad \(B\) tiene como sucesoras a \(D\) y \(E\):

\[
LF_B=\min(LS_D,LS_E)=\min(11,7)=7,
\]

\[
LS_B=7-3=4.
\]

Finalmente, \(A\) tiene como sucesoras a \(B\) y \(C\):

\[
LF_A=\min(LS_B,LS_C)=\min(4,6)=4,
\]

\[
LS_A=4-4=0.
\]

---

## 15. Holgura total

La holgura total de una actividad es

\[
TF_a=LS_a-ES_a.
\]

También puede calcularse como

\[
TF_a=LF_a-EF_a.
\]

Ambas expresiones deben proporcionar el mismo resultado.

La holgura total mide cuánto puede retrasarse una actividad, respecto de su programación temprana, sin retrasar la fecha mínima de finalización del proyecto.

### Ejemplos

Para la actividad \(C\):

\[
TF_C=LS_C-ES_C=6-4=2.
\]

También:

\[
TF_C=LF_C-EF_C=11-9=2.
\]

Esto significa que \(C\) puede desplazarse hasta dos unidades de tiempo sin aumentar la duración total de 19 unidades.

Para la actividad \(E\):

\[
TF_E=LS_E-ES_E=7-7=0.
\]

La actividad \(E\) no tiene margen de retraso y es crítica.

---

## 16. Holgura libre

La holgura libre mide cuánto puede retrasarse una actividad sin retrasar el inicio temprano de ninguna de sus sucesoras inmediatas.

Si la actividad tiene sucesoras,

\[
FF_a=
\min_{s\in S(a)}ES_s-EF_a.
\]

Se lee:

> “la holgura libre de \(a\) es el menor inicio temprano de sus sucesoras menos el final temprano de \(a\)”.

Si la actividad es final,

\[
FF_a=T-EF_a.
\]

### Ejemplo de la actividad \(D\)

La única sucesora de \(D\) es \(F\), cuyo inicio temprano es 13. El final temprano de \(D\) es 11:

\[
FF_D=ES_F-EF_D=13-11=2.
\]

Por tanto, \(D\) puede retrasarse dos unidades sin modificar siquiera el inicio temprano de \(F\).

### Ejemplo de la actividad \(C\)

Las sucesoras de \(C\) son \(D\) y \(G\), ambas con inicio temprano 9:

\[
FF_C=\min(ES_D,ES_G)-EF_C
=\min(9,9)-9=0.
\]

Aunque \(C\) tiene una holgura total de 2, su holgura libre es cero. Si \(C\) se retrasa, retrasará inmediatamente el inicio temprano de \(D\) y de \(G\), aunque todavía podría no retrasar el final global del proyecto.

Generalmente se cumple

\[
0\leq FF_a\leq TF_a.
\]

---

## 17. Actividades críticas

Una actividad es crítica cuando su holgura total es cero:

\[
a\text{ es crítica}
\quad\Longleftrightarrow\quad
TF_a=0.
\]

Esto significa que sus tiempos tempranos y tardíos coinciden:

\[
ES_a=LS_a
\qquad\text{y}\qquad
EF_a=LF_a.
\]

En el ejemplo, las actividades críticas son

\[
\{A,B,E,F,H\}.
\]

Un retraso en cualquiera de ellas, si no se compensa mediante una reducción posterior, retrasa la finalización del proyecto.

---

## 18. Arcos críticos y camino crítico

No basta con seleccionar todas las actividades de holgura cero. Para formar un camino crítico continuo, las actividades deben estar conectadas mediante arcos críticos.

Un arco \((u,v)\) es crítico cuando se cumplen estas condiciones:

\[
(u,v)\in E,
\]

\[
TF_u=TF_v=0,
\]

\[
EF_u=ES_v.
\]

La última igualdad indica que la sucesora comienza exactamente cuando termina la predecesora, sin separación temporal.

Un camino crítico es un camino dirigido desde una actividad inicial hasta una actividad final, formado únicamente por actividades críticas y arcos críticos.

En el ejemplo, el camino crítico es

\[
A\rightarrow B\rightarrow E\rightarrow F\rightarrow H.
\]

Su duración es

\[
4+3+6+4+2=19.
\]

Esta suma coincide con la duración mínima del proyecto:

\[
D(\pi)=T.
\]

Puede existir más de un camino crítico. En ese caso, todos los caminos críticos tienen una duración igual a \(T\), y el proyecto es especialmente sensible porque existen varias cadenas sin holgura.

---

## 19. Tabla completa del ejemplo

Los resultados del ejemplo son:

| Actividad | Duración | ES | EF | LS | LF | Holgura total | Holgura libre | Crítica |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | 4 | 0 | 4 | 0 | 4 | 0 | 0 | Sí |
| B | 3 | 4 | 7 | 4 | 7 | 0 | 0 | Sí |
| C | 5 | 4 | 9 | 6 | 11 | 2 | 0 | No |
| D | 2 | 9 | 11 | 11 | 13 | 2 | 2 | No |
| E | 6 | 7 | 13 | 7 | 13 | 0 | 0 | Sí |
| F | 4 | 13 | 17 | 13 | 17 | 0 | 0 | Sí |
| G | 3 | 9 | 12 | 14 | 17 | 5 | 5 | No |
| H | 2 | 17 | 19 | 17 | 19 | 0 | 0 | Sí |

La duración mínima del proyecto es

\[
T=19.
\]

El camino crítico es

\[
A-B-E-F-H.
\]

---

## 20. Interpretación del nodo de una actividad

La aplicación representa cada actividad mediante un nodo que contiene sus principales valores temporales. Una distribución habitual es:

| Zona del nodo | Contenido |
|---|---|
| Cabecera | Identificador de la actividad |
| Cabecera o esquina superior | Duración \(d_a\) |
| Parte izquierda superior | Inicio temprano \(ES_a\) |
| Parte derecha superior | Final temprano \(EF_a\) |
| Parte izquierda inferior | Inicio tardío \(LS_a\) |
| Parte derecha inferior | Final tardío \(LF_a\) |
| Zona adicional | Holgura total \(TF_a\) |

Una forma compacta de leer el nodo es:

```text
┌──────────────────────────┐
│ Actividad A     d = 4    │
├────────────┬─────────────┤
│ ES = 0     │ EF = 4      │
├────────────┼─────────────┤
│ LS = 0     │ LF = 4      │
├────────────┴─────────────┤
│ Holgura total = 0        │
└──────────────────────────┘
```

Las actividades y los arcos críticos se resaltan visualmente para que pueda reconocerse el camino crítico directamente en el grafo.

---

## 21. Generación aleatoria de una red válida

La aplicación puede generar una red aleatoria sin ciclos. Para garantizarlo, primero se fija un orden de actividades:

\[
a_1,a_2,\ldots,a_n.
\]

Después solo se permiten arcos desde una actividad de índice menor hacia otra de índice mayor:

\[
(a_i,a_j)\in E
\quad\Longrightarrow\quad
i<j.
\]

Como todos los arcos avanzan en el orden de índices, no es posible regresar a una actividad anterior y, por tanto, no puede formarse un ciclo.

Para cada par permitido \((a_i,a_j)\), puede crearse una flecha con una probabilidad \(\rho\), donde

\[
0\leq\rho\leq 1.
\]

- un valor pequeño de \(\rho\) produce redes poco densas;
- un valor grande produce muchas relaciones de precedencia;
- opcionalmente puede exigirse que cada actividad, salvo la primera, tenga al menos una predecesora;
- después puede aplicarse la reducción transitiva para eliminar arcos redundantes.

Las duraciones pueden generarse, por ejemplo, como enteros aleatorios entre una duración mínima y una máxima.

> Este procedimiento garantiza una red válida, pero no genera todos los DAG posibles con la misma probabilidad. Su finalidad es didáctica y sirve para producir ejemplos variados de manera sencilla y reproducible.

---

## 22. Algoritmo matemático completo

Dada la información \((\mathcal A,P,d)\):

### Paso 1. Validar las actividades

Comprobar que los nombres son únicos y que

\[
\forall a\in \mathcal A,\qquad P(a)\subseteq \mathcal A\setminus\{a\}.
\]

Esta expresión reúne dos condiciones:

- todas las predecesoras pertenecen al proyecto;
- ninguna actividad es predecesora de sí misma.

### Paso 2. Construir los arcos

\[
E=\{(p,a)\in \mathcal A\times \mathcal A\mid p\in P(a)\}.
\]

### Paso 3. Construir las capas topológicas

Inicializar

\[
Q_0=\varnothing.
\]

En cada iteración:

\[
L_k=\{a\in \mathcal A\setminus Q_k\mid P(a)\subseteq Q_k\},
\]

\[
Q_{k+1}=Q_k\cup L_k.
\]

Si \(L_k=\varnothing\) y \(Q_k\neq \mathcal A\), rechazar la red porque contiene un ciclo.

### Paso 4. Construir los conjuntos de sucesoras

\[
S(a)=\{b\in \mathcal A\mid a\in P(b)\}.
\]

### Paso 5. Realizar el recorrido hacia delante

Siguiendo el orden topológico:

\[
ES_a=
\begin{cases}
0, & P(a)=\varnothing,\\[4pt]
\displaystyle\max_{p\in P(a)}EF_p, & P(a)\neq\varnothing,
\end{cases}
\]

\[
EF_a=ES_a+d_a.
\]

### Paso 6. Calcular la duración del proyecto

\[
T=\max_{a\in \mathcal A_{\mathrm{fin}}}EF_a.
\]

### Paso 7. Realizar el recorrido hacia atrás

Siguiendo el orden topológico inverso:

\[
LF_a=
\begin{cases}
T, & S(a)=\varnothing,\\[4pt]
\displaystyle\min_{s\in S(a)}LS_s, & S(a)\neq\varnothing,
\end{cases}
\]

\[
LS_a=LF_a-d_a.
\]

### Paso 8. Calcular las holguras

\[
TF_a=LS_a-ES_a=LF_a-EF_a,
\]

\[
FF_a=
\begin{cases}
\displaystyle\min_{s\in S(a)}ES_s-EF_a,
& S(a)\neq\varnothing,\\[6pt]
T-EF_a,
& S(a)=\varnothing.
\end{cases}
\]

### Paso 9. Identificar actividades y arcos críticos

\[
TF_a=0
\]

identifica una actividad crítica.

Un arco crítico debe cumplir además

\[
EF_u=ES_v.
\]

### Paso 10. Enumerar los caminos críticos

Se recorren los arcos críticos desde las actividades iniciales críticas hasta las actividades finales críticas. Cada recorrido completo constituye un camino crítico.

---

## 23. Relación con las estimaciones PERT de tres valores

La estructura del grafo y los algoritmos de recorrido no dependen de cómo se haya obtenido la duración de cada actividad.

En el PERT clásico, cada actividad tiene tres estimaciones:

- \(o_a\): duración optimista;
- \(m_a\): duración más probable;
- \(p_a\): duración pesimista.

Se utilizan aquí las letras \(o\), \(m\) y \(p\) para evitar confundir la estimación optimista con el nombre de una actividad.

La duración esperada tradicional es

\[
t_{e,a}=\frac{o_a+4m_a+p_a}{6}.
\]

Se lee:

> “el tiempo esperado de la actividad \(a\) es la duración optimista más cuatro veces la duración más probable más la duración pesimista, dividido todo ello entre seis”.

La estimación más probable recibe un peso cuatro veces mayor que cada extremo.

La aproximación clásica de la varianza es

\[
\operatorname{Var}(D_a)
=
\left(\frac{p_a-o_a}{6}\right)^2.
\]

La duración esperada \(t_{e,a}\) puede utilizarse como \(d_a\) en los cálculos CPM anteriores.

Sin embargo, debe tenerse presente que calcular el camino crítico con duraciones esperadas no recoge por sí solo todos los efectos de la incertidumbre. Una ampliación más completa puede incluir:

- varianza de un camino;
- probabilidad de terminar antes de una fecha objetivo;
- cambios de camino crítico debidos a la variabilidad;
- simulación de Monte Carlo;
- índices de criticidad de las actividades.

---

## 24. Limitaciones del modelo básico

El modelo actual no incluye todavía:

- relaciones inicio-inicio, fin-fin o inicio-fin;
- adelantos o retrasos entre actividades;
- calendarios laborales y días no laborables;
- restricciones de recursos;
- nivelación o asignación de recursos;
- interrupción de actividades;
- fechas límite impuestas;
- costes directos e indirectos;
- compresión de plazos;
- simulación probabilística completa.

Estas extensiones pueden añadirse posteriormente sin modificar la idea fundamental: las actividades forman un conjunto, las precedencias forman una relación dirigida y los tiempos se calculan siguiendo un orden topológico.

---

## 25. Glosario de lectura de fórmulas

| Símbolo | Lectura habitual | Significado |
|---|---|---|
| \(a\in \mathcal A\) | “\(a\) pertenece a \(\mathcal A\)” | \(a\) es un elemento de \(\mathcal A\) |
| \(a\notin \mathcal A\) | “\(a\) no pertenece a \(\mathcal A\)” | \(a\) no es un elemento de \(\mathcal A\) |
| \(X\subseteq Y\) | “\(X\) es subconjunto de \(Y\)” | todo elemento de \(X\) está en \(Y\) |
| \(\varnothing\) | “conjunto vacío” | conjunto sin elementos |
| \(\mathcal A\setminus Q\) | “\(\mathcal A\) menos \(Q\)” | elementos de \(\mathcal A\) que no están en \(Q\) |
| \(X\cup Y\) | “unión de \(X\) e \(Y\)” | elementos de uno u otro conjunto |
| \(\mathcal A\times \mathcal A\) | “producto cartesiano de \(\mathcal A\) por \(\mathcal A\)” | todos los pares ordenados posibles |
| \(\mid\) | “tal que” | introduce una condición en un conjunto |
| \(\forall\) | “para todo” | la afirmación vale para todos los elementos |
| \(\exists\) | “existe” | al menos un elemento cumple la condición |
| \(\max\) | “máximo” | el mayor valor del conjunto |
| \(\min\) | “mínimo” | el menor valor del conjunto |
| \(\Longleftrightarrow\) | “si y solo si” | equivalencia en ambos sentidos |
| \((u,v)\in E\) | “el arco \((u,v)\) pertenece a \(E\)” | existe una flecha de \(u\) a \(v\) |

---

## 26. Idea esencial del método

Toda la lógica puede resumirse en cuatro ideas:

1. **Una actividad solo puede incorporarse al orden cuando todas sus predecesoras ya han sido incorporadas.**
2. **En el recorrido hacia delante se espera a la predecesora que termina más tarde.**
3. **En el recorrido hacia atrás se respeta a la sucesora que necesita comenzar antes.**
4. **Las actividades sin holgura forman las cadenas que controlan la duración mínima del proyecto.**

La teoría de conjuntos proporciona una formulación precisa de la estructura. El orden topológico garantiza que los cálculos se realizan en una secuencia válida. Los recorridos hacia delante y hacia atrás transforman esa estructura lógica en un calendario temporal y permiten identificar el camino crítico.
