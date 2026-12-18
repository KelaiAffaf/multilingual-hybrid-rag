---
title: "AI, Medicine & the Brain 01: How the Brain Inspired Neural Networks, and Where the Analogy Breaks"
summary: From the 1943 model neuron to modern deep learning. What artificial neurons borrowed from biology, what they never copied, and why that gap matters when you read headlines about "AI brains".
date: 2026-10-25
time: 10:00
series: AI, Medicine & the Brain
part: 1
tags: Neuroscience, Neural Networks, Deep Learning, History
cover: /blog/ai-medicine-brain-01-brain-inspired-networks/cover.jpg
---

> **AI, Medicine & the Brain** is a six-part series: how the brain inspired AI, memory and attention, what works in medical AI today, risks and rules, a hands-on clinical notes lab, and how your own brain learns best. Start here.

## Why a builder should care about neurons

You use "neural networks" every day. The name suggests a copy of the brain. It is not. It is a loose inspiration that turned into its own engineering field.

Knowing where the inspiration ends helps you in two ways:

- You read claims like "this model thinks like a human" with the right level of doubt.
- You see where today's AI is weak (energy, lifelong learning) and where research is heading.

## A biological neuron in four parts

![A biological neuron next to an artificial neuron, and four places where the analogy breaks](/blog/ai-medicine-brain-01-brain-inspired-networks/neurons.svg)

- **Dendrites** receive signals from other neurons.
- **The cell body** adds up those signals.
- **The axon** fires an electrical spike when the total crosses a threshold.
- **Synapses** connect neurons. Some links are strong, some weak, and their strength changes with experience.

Your brain has about **86 billion neurons** and runs on roughly **20 watts**, about the power of a dim light bulb.

## The artificial neuron: arithmetic, not biology

In 1943, Warren McCulloch and Walter Pitts proposed a simple model neuron: it takes inputs, adds them, and outputs 1 if the sum passes a threshold. In 1958, Frank Rosenblatt built the **perceptron**, a version that could learn its own weights from examples.

A modern [artificial neuron](/glossary/artificial-neuron) still follows that recipe:

1. Multiply each input by a **weight**.
2. Add them up, plus a **bias**.
3. Pass the result through an **activation function**, such as ReLU.

```python
import numpy as np

def neuron(x, w, b):
    z = np.dot(w, x) + b      # weighted sum
    return max(0.0, z)        # ReLU activation

print(neuron(np.array([0.5, 1.0]), np.array([0.8, -0.2]), 0.1))  # 0.3
```

Stack thousands of these in layers and you get a neural network. Stack billions and train them on text, and you get an [LLM](/glossary/llm).

## Ideas that really came from the brain

Some ideas did cross over from neuroscience, and they worked.

- **Learning by changing connections.** In 1949, Donald Hebb proposed that a link between two neurons grows stronger when they are active together. [Hebbian learning](/glossary/hebbian-learning) is often summarized as "cells that fire together wire together". Neural networks also learn by changing connection strengths, even if the rule is different.
- **Layers of simple features.** In the late 1950s and 1960s, David Hubel and Torsten Wiesel found cells in the visual cortex that respond to edges, and other cells that combine them. They received a Nobel Prize in 1981. Kunihiko Fukushima's Neocognitron (1980) copied this layered idea, and it led to the convolutional networks (CNNs) that still power medical imaging.
- **Attention.** The brain focuses on a few signals and ignores the rest. Transformers use a mechanism with the same name. Part 2 shows how different the two really are.

## Where the analogy breaks

Here are four big gaps.

**1. Spikes and timing.** Real neurons send short electrical spikes, and *when* a spike arrives matters. Most artificial networks pass smooth numbers in one go, with no timing at all. Spiking neural networks and neuromorphic chips try to close this gap, but they remain a research area.

**2. Energy.** Your brain learns and thinks on about 20 watts. Training a frontier model uses large data centers for weeks. The brain is far more efficient per operation, and nobody fully knows why.

**3. Backpropagation.** Networks learn with backpropagation (popularized in 1986 by Rumelhart, Hinton and Williams): the error at the output travels backward through every layer to adjust every weight. Most neuroscientists think the brain cannot do this exactly. Real synapses mostly learn from local signals. How the brain assigns credit across many layers is still an open question.

**4. Lifelong learning.** You learn a new word today and keep the old ones. A neural network trained on a new task often loses the old one. This is called [catastrophic forgetting](/glossary/catastrophic-forgetting), first described by McCloskey and Cohen in 1989. It is one reason models are trained in big batches and then frozen.

## What this means for you

- **Read "brain-like" claims with care.** A network borrows a few ideas from the brain. It does not reproduce how the brain works.
- **Neuroscience still feeds AI.** Replay, attention, and memory systems all inspired real techniques. Part 2 covers memory.
- **AI also feeds neuroscience.** Researchers now compare network activity with brain recordings to test theories of vision and language. The arrow goes both ways.

### What you learned

- A biological neuron sums its inputs and fires a spike. An artificial neuron computes a weighted sum and an activation.
- The perceptron (1958) was the first artificial neuron that learned its own weights.
- Hebb's idea and the layered visual cortex inspired learning rules and CNNs.
- The brain uses spikes, runs on about 20 watts, probably doesn't use backpropagation, and learns without forgetting.

### Exercise

Write the `neuron` function above, then add a second neuron and a second layer. Change one weight and watch how the output changes. You just built the smallest possible neural network.

## Next in the series

**Part 2: [attention and memory](/blog/ai-medicine-brain-02-attention-and-memory).** Working memory, the hippocampus, and the context window: same words, different machines.
