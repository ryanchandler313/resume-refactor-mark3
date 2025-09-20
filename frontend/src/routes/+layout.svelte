<script lang="ts">
	import '../app.css';
</script>

<main>
	<nav>
		<a href="/">Home</a>
		<a href="/resumes">Resumes</a>
		<a href="/jobs">Job Descriptions</a>
		<a href="/compare">Compare</a>
	</nav>
	
	<slot />
</main>

<style>
	nav {
		padding: 1rem;
		background: #f0f0f0;
		margin-bottom: 2rem;
	}
	
	nav a {
		margin-right: 1rem;
		text-decoration: none;
		color: #333;
	}
	
	nav a:hover {
		text-decoration: underline;
	}
	
	main {
		max-width: 1200px;
		margin: 0 auto;
	}
</style>