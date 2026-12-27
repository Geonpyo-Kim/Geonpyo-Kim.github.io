---
title: "[논문 리뷰] Transformer: Decoder 위주 설명"
date: "2026-01-17"
slug: "transformer-decoder"
category: "AI & VLA Foundation"
lang: "KR"
summary: "The Illustrated Transformer에서 아쉬웠던 Decoder 내부 연산(Masked Self-Attention, Cross-Attention, Linear & Softmax) 행렬 관점 보충 설명."
thumbnail: "assets/images/blog/transformer-decoder/fig1.png"
thumbnailLabel: "Decoder"
sourceUrl: "https://tyrese-kim.tistory.com/entry/Transformer-Decoder-%EC%9C%84%EC%A3%BC-%EC%84%A4%EB%AA%85"
---

Transformer는 2017년 구글에서 발표한 논문 "Attention is All You Need"에 소개된 모델이다.

https://proceedings.neurips.cc/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html

논문만 보고 이 모델을 바로 이해하기는 어려울 수 있는데, 아래 "The Illustrated Transformer" 글이 이를 잘 설명했다.

https://jalammar.github.io/illustrated-transformer/

이 글은 Encoder와 Decoder에서 일어나는 일들을 따로 나누어 설명한다.
특히 Encoder 부분이 정리가 정말 잘 되어 있다.
다만 Decoder 부분은 설명이 좀 부실해서, Transformer를 처음 접하는 입장에서 어렵게 느껴졌다.
그래서 Transformer를 공부하는 분들을 위해 Decoder 부분에 대한 설명을 덧붙이려 한다.

"The Illustrated Transformer" 글을 다 읽어보고, 이 글을 읽는 것을 추천한다.

---

![Transformer Encoder-Decoder overview](assets/images/blog/transformer-decoder/fig1.png)

## Encoder의 마지막 출력

여느 encoder와 동일하게, 마지막 encoder의 출력도 여러 벡터들이다.
그런데 decoder로 전달되는 값이 벡터가 아닌 $K, V$ 행렬인 것을 알 수 있다.
이렇게 전달하는 이유는 Decoder에서 encoder-decoder attention 연산을 수행하기 때문이다.
그냥 벡터 $n$개가 decoder에 전달되면 attention 연산을 할 수 없으니, 이 벡터들에 weight matrix를 곱하여 Key, Value 행렬을 만드는 것이다.

---

## Decoder 1개의 내부 연산

하나의 Decoder 내부에서는 **masked self-attention → cross-attention → feed forward neural network** 순서로 연산이 진행된다.

### 1. Masked self-attention

이를 사용하는 목적은 지금까지 생성된 단어들 간의 관계를 파악하는 것이다.
기본적인 연산 방식은 self-attention과 동일하다.

예를 들어, Decoder가 현재까지 'I', 'am', 'a'이라는 단어를 출력한 상황을 가정해보자.
그럼 각 단어에 대한 query, key, value를 만들고, self-attention 연산을 수행한다.
아래 수식은 query 행렬 $Q$와 key 행렬 $K$의 dot product 연산을 보여준다.

$$QK^T = \begin{bmatrix} q_1 k_1 & q_1 k_2 & q_1 k_3 \\ q_2 k_1 & q_2 k_2 & q_2 k_3 \\ q_3 k_1 & q_3 k_2 & q_3 k_3 \end{bmatrix}$$

여기서 Masking이라는 개념이 하나 추가된다. 단어를 출력하는 과정에서 미래의 단어를 컨닝하지 못하게 해야 하기 때문이다.
'I' 단어는 'am', 'a'라는 단어와의 관계를 알면 안 되고, 'am' 단어는 'a'라는 단어와의 관계를 알면 안 된다.
위 수식에서 대각선의 오른쪽 윗부분($q_1 k_2, q_1 k_3, q_2 k_3$)이 그 관계를 표현하고 있다.

따라서 이 컨닝을 방지하기 위해서 대각선의 오른쪽 윗부분을 모두 음의 무한대로 처리한다.

$$\text{Masked}(QK^T) = \begin{bmatrix} q_1 k_1 & -\infty & -\infty \\ q_2 k_1 & q_2 k_2 & -\infty \\ q_3 k_1 & q_3 k_2 & q_3 k_3 \end{bmatrix}$$

음의 무한대를 사용하는 이유는 이후 softmax 함수를 사용하기 때문이다.
softmax 함수에 음의 무한대를 입력하면 값이 0이 되므로, 먼저 출력된 단어가 나중에 출력된 단어를 컨닝하는 것을 방지할 수 있다.
최종적으로 이 masked self-attention의 출력은 새로운 Query $Q$가 된다.

### 2. Cross-attention

1번에서 나온 Query는 cross-attention 과정을 거치게 된다.
이는 encoder-decoder attention이라고도 불리는데, encoder의 정보와 decoder의 정보를 모두 attention 연산에 사용하기 때문이다.
이 attention에서 Query는 Decoder의 masked self-attention에서 나온 결과이며, Key와 Value는 앞서 설명했던 Encoder의 마지막 출력이다.

cross-attention의 연산 방식은 self-attention과 완전히 동일하다.
다만 기존 self-attention은 한 문장 속 단어들 간의 관계를 찾기 위해 사용한 것이나, cross-attention은 Decoder가 출력할 단어가 Encoder의 단어 중 무엇과 가장 관련 있는지를 찾기 위해 사용하는 것이다.

### 3. Feed forward neural network

cross-attention을 거친 출력은 기본적인 neural network와 skip-connection 연산을 거쳐 decoder에서 빠져나온다.

지금까지의 과정이 Decoder 1개의 내부에서 일어나는 일이다. **Transformer는 이러한 Decoder를 6개 쌓아올려 만든 구조이다.**

---

## Linear Layer & Softmax Layer

위 과정을 다 거치고 나면 벡터가 나오는데, 이는 최종적으로 linear layer와 softmax layer를 거친다.

![Linear and Softmax layers](assets/images/blog/transformer-decoder/fig2.png)

### Linear Layer

Linear layer의 입력은 Decoder에서 나온 벡터이다.
출력 역시 벡터인데, 모델이 알고 있는 전체 단어의 개수에 따라 달라진다.
만약 모델이 알고 있는 전체 단어의 수가 10,000개라면 linear layer가 출력하는 벡터의 차원은 10,000차원이다.
이 벡터의 한 원소는 단어 1개에 대응되며(예: 0번째 원소는 'apple', 1번째 원소는 'banana'), 값이 가장 큰 index가 Transformer가 어떤 단어를 출력할지 알려준다.

### Softmax Layer

Softmax layer는 linear layer에서 나온 출력 벡터를 확률로 변환해주는 도구이다.
이 벡터의 원소 중 최댓값을 찾고, 그 index에 해당하는 단어를 결과로 출력한다.

"The Illustrated Transformer" 글의 Decoder 관련 설명이 아쉬워서 작성한 글. 끝!
