# Fold–Spin Machine

A C++ implementation of a fold–spin arithmetic system and its extension into a multi-wheel operator machine with projection, drift, and curvature.

This project explores number representation and computation as a state machine over modular decompositions rather than scalar arithmetic.

---

## Overview

The Fold–Spin Machine represents an integer `n` as:

n = spin * W + residue

Where:

* W is a chosen modulus (wheel size)
* spin tracks coarse-scale structure
* residue tracks fine-scale position within the wheel

Updates are performed using a fold operator that:

* avoids explicit division
* preserves exact reconstruction
* maintains canonical residue bounds

---

## Core Concepts

### 1. Fold–Spin Representation

A number is stored as:

* spin (coarse component)
* residue (bounded modulo W)

This enables:

* exact reconstruction
* incremental updates without recomputation

---

### 2. Generative Operator (Fold)

The core operator updates state:

(s, r) → (s', r') such that n' = n + Δ

It computes:

* local residue update
* carry propagation into spin
* canonical normalization

This is the irreducible primitive of the system.

---

### 3. Multi-Wheel Architecture

Multiple wheels (moduli) are composed:

W0, W1, W2, ...

Each level maintains its own (spin, residue) pair.

This enables:

* simultaneous representations at multiple scales
* projection between levels
* geometric interpretation of computation

---

### 4. Projection, Drift, and Curvature

The system defines:

* Projection: mapping state between wheels
* Drift: mismatch between projected and actual states
* Curvature: non-commutativity of update vs projection

Curvature reveals when representation constraints (such as coprime charts) introduce path dependence.

---

### 5. Context and Operators

The machine is structured as:

* Forms: state representations
* Operators:

  * Generative (fold)
  * Projective (π maps)
  * Corrective (drift/curvature)
* Constraints: moduli, coprime charts
* Contexts: compositions of operators with cached assets

---

### 6. Extended Operators

The system includes demonstrations of higher-level operators:

* Syzygy operator (paired wheel coordination)
* Sieve shadow map (composite detection over residues)
* FFT-like transform (phasor mapping of residues)

---

## Build

Using clang:

clang++ -std=c++17 fold_machine.cpp -o fold_machine

Or with Make:

make

---

## Run

./fold_machine

---

## What the Program Demonstrates

* Single-wheel fold–spin updates
* Multi-wheel state evolution
* Drift and curvature measurement
* Representation switching
* Sieve and FFT-like operations

---

## Why This Exists

Traditional arithmetic treats numbers as scalar values.

This system treats numbers as structured states under operators.

It makes explicit:

* how representations affect computation
* how constraints introduce distortion
* how multi-scale systems interact

---

## File

fold_machine.cpp — full implementation including core operator, multi-wheel system, context handling, and demonstration main program. 

---

## Notes

This is an experimental, research-oriented system.

It is not intended as a replacement for standard arithmetic, but as a framework for exploring representation-driven computation.

---
