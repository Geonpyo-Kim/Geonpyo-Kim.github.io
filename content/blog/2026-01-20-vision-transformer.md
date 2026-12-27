---
title: "[논문 리뷰] Vision Transformer"
date: "2026-01-20"
slug: "vision-transformer"
category: "AI & VLA Foundation"
lang: "KR"
summary: "Patch Embedding부터 Encoder 수식(1)~(4), Classification Head, 그리고 Inductive Bias와 Scaling 관점의 Discussion까지 정리."
thumbnail: "assets/images/blog/vit/fig1.png"
thumbnailLabel: "ViT"
sourceUrl: "https://tyrese-kim.tistory.com/entry/Vision-Transformer-Method-%EC%83%81%EC%84%B8-%EC%84%A4%EB%AA%85-Discussion%EA%B9%8C%EC%A7%80"
---

## 서론

논문 "[An image is worth 16x16 words: Transformers for image recognition at scale](https://arxiv.org/pdf/2010.11929)"에 나온 Vision Transformer(ViT)를 다루는 글이다.

Vision Transformer는 NLP 분야에서 사용하던 Transformer를 Vision에 적용한 연구이다.
이때 이후로 Vision 분야에서는 CNN 기반 모델보다 Transformer가 주류를 이루었으니, 패러다임을 바꾼 연구라고 볼 수 있다.
본 글에서는 Vision Transformer 아키텍처에 대해 구체적으로 설명하고, 마지막에 Transformer가 주류를 이루게 된 이유를 이야기하며 마무리하려 한다.
개인적으로 ViT와 CNN의 차이를 통해 Transformer의 장점을 파악하는 부분이 흥미로워서, 이 글을 읽는 분들께 글의 마지막 'Discussion'은 꼭 읽어보시는 것을 추천한다.

![ViT 아키텍처](assets/images/blog/vit/fig1.png)

## Transformer Encoder에 들어갈 input $\mathbf{z}_0$를 만드는 과정

1. 최초 input은 2D 이미지이다: $\mathbf{x} \in \mathbb{R}^{H \times W \times C}$. 여기서 $H, W$는 image의 가로·세로, $C$는 channel의 수를 의미한다. 일반적인 RGB 2D image에서는 $C = 3$이다.
2. input 2D 이미지를 $N$개의 patch로 나눈다. 그중 $n$번째 patch는 $\mathbf{x}_p^n \in \mathbb{R}^{P^2 \times C}$로 정의된다. $P$는 정사각형 patch의 가로·세로 길이를 의미한다.
3. $N$개의 2D patch는 모두 1D flattened patch로 바꾼다: $\mathbf{x}_p^n \in \mathbb{R}^{P^2 \cdot C}$, 전체는 $\mathbf{x}_p \in \mathbb{R}^{N \times (P^2 \cdot C)}$.
4. 1D flattened patch에 행렬 $\mathbf{E}$를 곱하여 차원을 $D$로 만든다. 벡터의 차원을 바꾸는 이유는 2가지이다. 첫째, Transformer 모델은 모든 layer에서 일정한 크기의 벡터를 사용하기 때문이다. 둘째, 변환 과정을 학습 가능하게 만들기 위해서이다. $\mathbf{E} \in \mathbb{R}^{(P^2 \cdot C) \times D}$는 학습 가능한(trainable) 행렬이며, $\mathbf{x}_p^n \mathbf{E} \in \mathbb{R}^D$ 결과를 **patch embedding**이라고 부른다.

![Patch embedding](assets/images/blog/vit/fig2.png)

$\mathbf{x}_p^n \mathbf{E} \in \mathbb{R}^D$는 위 그림에서 분홍색 부분에 해당한다.

5. $\mathbf{x}_{\text{class}}, \mathbf{E}_{\text{pos}}$를 통해 Transformer에 들어갈 $\mathbf{z}_0$를 만든다.

![Class token and position embedding](assets/images/blog/vit/fig3.png)

우선 $\mathbf{E}_{\text{pos}} \in \mathbb{R}^{(N+1) \times D}$는 각 벡터의 위치 정보를 알려주는 position embedding이다. 논문에서는 1D position embedding 기법을 사용했다. (2D-aware position embedding이 큰 이점이 없었기 때문이라고 한다.)

$\mathbf{x}_{\text{class}}$는 class의 라벨 정보를 담아내기 위해 필요한 learnable 벡터이다.

## Transformer Encoder 내부에서 일어나는 일

이제 Transformer Encoder 내부에서 일어나는 일을 알아보자. 이는 기존 Transformer와 거의 동일하다.

![Transformer Encoder](assets/images/blog/vit/fig4.png)

![ViT equations (1)-(4)](assets/images/blog/vit/fig5.png)

우선 논문의 수식은 위처럼 4개로 구성되어 있는데, transformer encoder와 관련된 수식은 (1), (2), (3)이다.
이러한 Encoder가 $L$개 쌓여 있다는 점만 유의하면 수식을 쉽게 이해할 수 있다.

- **(1)**: 앞서 만든 $\mathbf{z}_0$가 transformer encoder를 거치게 한다.
- **(2)**: Layer Normalization과 Multi-Head Attention을 거친다. Residual Connection도 포함되어 있다.

![MSA block](assets/images/blog/vit/fig6.png)

- **(3)**: 중간 값인 $\mathbf{z}'_\ell$이 Layer Normalization과 MLP(Multi-Layer Perceptron)를 거친다. 이 과정 역시 Residual Connection을 포함하고 있다.

![MLP block](assets/images/blog/vit/fig7.png)

> cf. encoder 내부에 MLP가 있는 이유는 모델에 non-linearity를 부여하기 위해서이다. attention 연산은 주로 행렬 곱셈과 같은 선형 연산 위주이므로, 모델이 비선형적인 복잡한 패턴을 학습하게 하기 위해 MLP를 추가한 것이다.

아무튼 이 transformer encoder의 최종 출력은 $\mathbf{z}_L \in \mathbb{R}^{(N+1) \times D}$가 된다.

## 최종 Classification 단계

Transformer encoder는 $N+1$개의 벡터를 출력한다.
논문에서는 이 중 class 정보를 포함하고 있는 첫 번째 벡터 $\mathbf{z}_L^0$만 사용하여 예측을 진행한다. (수식 (4))

$$\mathbf{y} = \text{LN}(\mathbf{z}_L^0)$$

1. 우선 $\mathbf{z}_L^0$를 Layer Normalization을 거치게 한다.
2. 이후 MLP를 거쳐 class를 예측한다.

![Classification head](assets/images/blog/vit/fig8.png)

## Discussion

본 논문의 실험 섹션 등을 통해 알 수 있는 재밌는 사실이 하나 있다.
바로 Transformer는 **모델 scaling과 데이터 scaling**을 하는 데 유용한 아키텍처임을 보여준다는 점이다.
ViT는 데이터셋 사이즈가 커짐에 따라 더 좋은 성능을 발휘한다.

그 이유는 논문의 '3. Method'에 있는 **inductive bias**와 관련이 있다.

![Inductive bias](assets/images/blog/vit/fig9.png)

이 문단은 ViT가 CNN에 비해 이미지에 대한 고정 관념(inductive bias)이 적다는 것을 설명한다.
CNN은 locality를 가진 모델이다. "이미지의 픽셀은 주변 픽셀과 관련이 깊다"와 같은 고정 관념을 가진 채로 학습한다는 뜻이다. 이 덕분에 데이터 수가 적을 때에도 학습이 잘 된다.

반면 ViT는 locality가 거의 없고 대부분 global한 특성이다. self-attention이 특정 지역만 보는 게 아니라 이미지 전체를 보며, position embedding 역시 초기에는 위치에 대한 정보가 없기 때문이다.
따라서 데이터가 적을 땐 ViT가 CNN보다 성능이 안 나올 수 있지만, 데이터가 아주 많아지면 이런 편향에 갇히지 않고 더 유연하게 패턴을 학습할 수 있게 되는 것이다.

이 특성은 실험 그래프(Figure 4)에서도 확인된다.

![Figure 4 scaling comparison](assets/images/blog/vit/fig10.png)

데이터 수가 적은 경우(10M)에는 ResNet의 성능이 압도적이었지만, 데이터 수가 커지면서 ViT의 성능이 ResNet을 역전한 것을 볼 수 있다.
이를 통해 데이터 수와 모델 크기가 커질 때는 Transformer를 사용하는 게 좋음을 보여주었다.
그래서 Transformer 기반 모델에 scaling을 강하게 적용하는 방법이 주류가 된 것이 아닐까 하는 생각이 든다.
