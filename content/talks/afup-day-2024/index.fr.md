---
title: "Symfony, architecture hexagonale et CQRS"
conference: 
  title: AFUP Day 2024
  link: https://event.afup.org/afup-day-2024/afup-day-2024-poitiers/
description: "Comment organiser une application Symfony avec des ports, des adaptateurs et des modèles distincts pour la lecture et l’écriture."
abstract: "Symfony met à disposition une riche bibliothèque de composants qui permet d'éviter de réinventer la roue. Grâce à Symfony, j'ai pu créer plusieurs applications en me concentrant sur les problématiques métiers plutôt que sur les détails techniques. Cependant, il est essentiel de bien concevoir une application pour garantir une évolution facile et une maintenance aisée. Pendant cette présentation, je vais vous montrer comment j'ai conçu l'architecture de mes applications en utilisant seulement quelques composants Symfony et en appliquant des patterns tels que l'architecture hexagonale et le CQRS."
slides: "afup-day-symfony-hexagonal-architecture-cqrs-ddd"
date: 2024-05-24
topics: ["software-architecture", "symfony", "design-patterns"]
related_posts: ["/blog/how-did-I-organize-my-last-symfony-project", "/blog/what-is-the-difference-between-cqs-and-cqrs-patterns"]
topic_featured: true
---

{{< external-link href="https://event.afup.org/afupday2024-interview-arnaud-langlade/" label="Entretien avec le conférencier" >}}

Je détaille cette organisation dans {{< local-link page="/blog/how-did-I-organize-my-last-symfony-project" label="mon article sur mon projet Symfony" >}} et dans {{< local-link page="/blog/what-is-the-difference-between-cqs-and-cqrs-patterns" label="mon article sur CQS et CQRS" >}}.
