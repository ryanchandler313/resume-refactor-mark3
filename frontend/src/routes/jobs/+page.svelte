<script lang="ts">
	let jobs: any[] = [];
	let loading = false;
	let message = '';

	async function loadJobs() {
		loading = true;
		try {
			const response = await fetch('http://localhost:2132/jobs');
			if (response.ok) {
				const data = await response.json();
				jobs = data.jobs || [];
			} else {
				message = 'Failed to load job descriptions';
			}
		} catch (error) {
			message = 'Error loading job descriptions: ' + error;
		}
		loading = false;
	}

	// Load jobs when component mounts
	loadJobs();
</script>

<svelte:head>
	<title>Job Descriptions - Resume Refactor</title>
</svelte:head>

<h1>Your Job Descriptions</h1>

{#if loading}
	<p>Loading job descriptions...</p>
{:else if message}
	<div class="message error">{message}</div>
{:else if jobs.length === 0}
	<div class="empty-state">
		<h2>No job descriptions uploaded yet</h2>
		<p>Go to the <a href="/">home page</a> to upload your first job description.</p>
	</div>
{:else}
	<div class="jobs-grid">
		{#each jobs as job}
			<div class="job-card">
				<h3>{job.filename || 'Untitled Job Description'}</h3>
				<p><strong>ID:</strong> {job.id}</p>
				<p><strong>Uploaded:</strong> {new Date(job.created_at).toLocaleDateString()}</p>
				{#if job.text_content}
					<details>
						<summary>Preview</summary>
						<div class="preview">
							{job.text_content.substring(0, 200)}...
						</div>
					</details>
				{/if}
			</div>
		{/each}
	</div>
{/if}

<div class="actions">
	<a href="/" class="button">Upload New Job Description</a>
	<button on:click={loadJobs}>Refresh</button>
</div>

<style>
	h1 {
		text-align: center;
		margin-bottom: 2rem;
	}

	.message {
		margin: 1rem 0;
		padding: 1rem;
		border-radius: 4px;
	}

	.message.error {
		background: #ffeaea;
		border: 1px solid #f44336;
	}

	.empty-state {
		text-align: center;
		padding: 3rem;
		background: #f9f9f9;
		border-radius: 8px;
		margin: 2rem 0;
	}

	.empty-state h2 {
		margin-bottom: 1rem;
		color: #666;
	}

	.empty-state a {
		color: #007acc;
		text-decoration: none;
	}

	.empty-state a:hover {
		text-decoration: underline;
	}

	.jobs-grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
		gap: 1rem;
		margin: 2rem 0;
	}

	.job-card {
		border: 1px solid #ddd;
		border-radius: 8px;
		padding: 1rem;
		background: white;
	}

	.job-card h3 {
		margin-top: 0;
		color: #333;
	}

	.job-card p {
		margin: 0.5rem 0;
		color: #666;
		font-size: 0.9rem;
	}

	.preview {
		background: #f5f5f5;
		padding: 0.5rem;
		border-radius: 4px;
		font-size: 0.8rem;
		margin-top: 0.5rem;
	}

	.actions {
		text-align: center;
		margin: 2rem 0;
		display: flex;
		gap: 1rem;
		justify-content: center;
	}

	.button, button {
		padding: 0.75rem 1.5rem;
		border-radius: 4px;
		text-decoration: none;
		border: none;
		cursor: pointer;
		font-size: 1rem;
	}

	.button {
		background: #007acc;
		color: white;
	}

	button {
		background: #f0f0f0;
		color: #333;
		border: 1px solid #ccc;
	}

	.button:hover, button:hover {
		opacity: 0.9;
	}
</style>