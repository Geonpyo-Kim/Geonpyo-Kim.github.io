---
title: "[1] Laplace Transforms (라플라스 변환)"
date: "2024-07-04"
slug: "laplace-transforms"
category: "Control Theory"
lang: "KR"
summary: "시간 영역 미분방정식을 s-plane으로 변환하는 Laplace Transform의 정의, 핵심 변환 공식·성질, 그리고 MATLAB 사용법 정리."
thumbnail: ""
thumbnailLabel: ""
sourceUrl: "https://tyrese-kim.tistory.com/entry/1-Laplace-Transforms-%EB%9D%BC%ED%94%8C%EB%9D%BC%EC%8A%A4-%EB%B3%80%ED%99%98"
---

## 서론

인간은 시간의 흐름에 따라 살기에, 우리에겐 시간의 영역(time domain)에서 표현되는 미분방정식이 익숙합니다.

그러나 시간 영역에서 표현된 미분방정식을, Laplace Transform을 통해 복소평면(s-plane)에서의 방정식으로 바꾸어 접근, 분석하는 것이 유용할 때가 많습니다.

cf. 사실 제어에서 미분방정식을 푸는 방법으로 State Space라는 개념도 있지만, 이는 좀 더 공부한 후에 기록하겠습니다.

## 정의

Laplace Transform의 정의는 [식 1]과 같습니다.

$$\mathcal{L}\{f(t)\} = F(s) = \int_{0}^{\infty} f(t) e^{-st}\,dt$$

*[식 1]*

## 중요한 공식, 성질

[표 1]의 공식들은 자주 사용됩니다. 그러니 손으로 한 번씩 작성해보며 공식들의 꼴을 눈에 익히시는 걸 추천드립니다.

| 구분 | 공식 |
| :--- | :--- |
| 기초 | $\displaystyle \mathcal{L}\{t^n\} = \frac{n!}{s^{n+1}}$ |
| | $\displaystyle \mathcal{L}\{e^{at}\} = \frac{1}{s-a}$ |
| | $\displaystyle \mathcal{L}\{\cos(wt)\} = \frac{s}{s^2+w^2}$ |
| | $\displaystyle \mathcal{L}\{\sin(wt)\} = \frac{w}{s^2+w^2}$ |
| $f(t)$의 미분 | $\displaystyle \mathcal{L}\left\{\frac{d^n f(t)}{dt^n}\right\} = s^n \mathcal{L}\{f(t)\} - s^{n-1} f(0) - s^{n-2} f'(0) - \cdots - f^{(n-1)}(0)$ |
| | $\displaystyle \mathcal{L}\left\{\frac{d^2 f(t)}{dt^2}\right\} = s^2 \mathcal{L}\{f(t)\} - s f(0) - f'(0)$ |
| | $\displaystyle \mathcal{L}\left\{\frac{df(t)}{dt}\right\} = s \mathcal{L}\{f(t)\} - f(0)$ |
| $F(s)$의 미분 | $\displaystyle \mathcal{L}\{t^n f(t)\} = (-1)^n \frac{d^n F(s)}{ds^n}$ |
| $f(t)$의 적분 | $\displaystyle \mathcal{L}\left\{\int_{0}^{t_1} \int_{0}^{t_2} \cdots \int_{0}^{t_n} f(t)\,dt\,dt_1\,dt_2 \cdots dt_{n-1}\right\} = \frac{F(s)}{s^n}$ |
| | $\displaystyle \mathcal{L}\left\{\int_{0}^{t} f(\tau)\,d\tau\right\} = \frac{F(s)}{s}$ |
| $F(s)$의 적분 | $\displaystyle \mathcal{L}\left\{\frac{f(t)}{t}\right\} = \int_{s}^{\infty} F(u)\,du$ |
| dirac-delta function | $\displaystyle \mathcal{L}\{\delta(t-a)\} = e^{-as}$ |
| hyperbolic function | $\displaystyle \mathcal{L}^{-1}\left(\frac{s}{s^2-w^2}\right) = \cosh(wt)$ |
| | $\displaystyle \mathcal{L}^{-1}\left(\frac{w}{s^2-w^2}\right) = \sinh(wt)$ |
| 주기 함수 | $\displaystyle \mathcal{L}\{f(t)\} = \frac{1}{1-e^{-Ts}} \int_{0}^{T} e^{-st} f(t)\,dt \quad (\text{if } f(t+T) = f(t))$ |

*[표 1]*

이를 외우실 필요는 전혀 없습니다.

라플라스 (역)변환을 할 때, 수식이 어디서 본 적 있는 꼴이라는 생각이 들면 '라플라스 변환표'를 검색하시면 될 것 같습니다.

[표 2]는 라플라스 변환의 성질을 정리한 표입니다.

| 성질 | 수식 |
| :--- | :--- |
| Linearity | $\displaystyle \mathcal{L}\{af(t) + bg(t)\} = aF(s) + bG(s)$ |
| s 이동 정리 | $\displaystyle \mathcal{L}\{e^{at} f(t)\} = F(s-a)$ |
| t 이동 정리 | $\displaystyle \mathcal{L}\{f(t-c) u_c(t)\} = e^{-cs} \mathcal{L}\{f(t)\}$ |
| initial value theorem | $\displaystyle \lim_{t \to 0} f(t) = \lim_{s \to \infty} s F(s)$ |
| final value theorem | $\displaystyle \lim_{t \to \infty} f(t) = \lim_{s \to 0} s F(s)$ |
| Convolution (합성곱) | $\displaystyle \mathcal{L}\{f(t) * g(t)\} = F(s) \cdot G(s)$ |

*[표 2]*

1, 2번 정도 보면 자연스레 외워질 것입니다.

참고로 t 이동 정리에 사용된 unit-step function, $u_c(t)$의 정의는 [식 2]와 같습니다.

$$u_c(t) = \begin{cases} 0, & \text{if } t < c \\ 1, & \text{if } t \ge c \end{cases}$$

*[식 2]*

## Laplace Transforms in MATLAB

y = sin(2t)를 MATLAB을 통해 변환하는 과정입니다.

![MATLAB에서 sin(2t)의 Laplace Transform 계산](assets/images/blog/laplace-transforms/fig1.png)

'syms' 명령어를 통해 s와 t라는 변수를 정의하고, 함수 f(t)를 작성합니다.

그리고 'laplace' 함수를 사용하면 F(s)가 계산됩니다. 이때 'laplace' 함수의 변수는 "f(t), t, s" 순서로 들어가야 합니다.
