# Source: Python Design Patterns

https://python-patterns.guide/

---

<!doctype html>
<html>
  <head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Python Design Patterns</title>
    <link rel="stylesheet" type="text/css"
          href="_static/style.css">
  </head>
  <body>
    
    <article>
      <section id="python-design-patterns">
<h1>Python Design Patterns<a class="headerlink" href="#python-design-patterns" title="Link to this heading">¶</a></h1>
<p>Welcome!</p>
<p>I’m <strong>Brandon Rhodes</strong>
(<a class="reference external" href="https://rhodesmill.org/brandon/">website</a>,
<a class="reference external" href="https://twitter.com/brandon_rhodes">Twitter</a>)
and this is my evolving guide to design patterns in the
<a class="reference external" href="https://www.python.org/">Python programming language</a>.</p>
<ul class="simple">
<li><p>This site is letting me collect my ideas about Python
and Design Patterns all in one place.</p></li>
<li><p>My hope is that these pages make the patterns more discoverable —
easier to find in web searches, and easier to read —
than when they were scattered across the videos and slides
of my <a class="reference external" href="http://rhodesmill.org/brandon/talks/">Python conference talks</a>.</p></li>
<li><p>The weight of other obligations makes my progress intermittent.
To check for new material,
simply visit the commit history of this site’s
<a class="reference external" href="https://github.com/brandon-rhodes/python-patterns">project repository on GitHub</a>,
where you can also select “Watch” to get updates.</p></li>
</ul>
<p>With those preliminaries complete, here are the patterns!</p>
<section id="gang-of-four-principles">
<h2>Gang of Four: Principles<a class="headerlink" href="#gang-of-four-principles" title="Link to this heading">¶</a></h2>
<div class="toctree-wrapper compound">
<ul>
<li class="toctree-l1"><a class="reference internal" href="gang-of-four/composition-over-inheritance/">The Composition Over Inheritance Principle</a><ul>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#problem-the-subclass-explosion">Problem: the subclass explosion</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#solution-1-the-adapter-pattern">Solution #1: The Adapter Pattern</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#solution-2-the-bridge-pattern">Solution #2: The Bridge Pattern</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#solution-3-the-decorator-pattern">Solution #3: The Decorator Pattern</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#solution-4-beyond-the-gang-of-four-patterns">Solution #4: Beyond the Gang of Four patterns</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#dodge-if-statements">Dodge: “if” statements</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#dodge-multiple-inheritance">Dodge: Multiple Inheritance</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#dodge-mixins">Dodge: Mixins</a></li>
<li class="toctree-l2"><a class="reference internal" href="gang-of-four/composition-over-inheritance/#dodge-building-classes-dynamically">Dodge: Building classes dynamically</a></li>
</ul>
</li>
</ul>
</div>
</section>
<section id="python-specific-patterns">
<h2>Python-Specific Patterns<a class="headerlink" href="#python-specific-patterns" title="Link to this heading">¶</a></h2>
<div class="toctree-wrapper compound">
<ul>
<li class="toctree-l1"><a class="reference internal" href="python/module-globals/">The Global Object Pattern</a><ul>
<li class="toctree-l2"><a