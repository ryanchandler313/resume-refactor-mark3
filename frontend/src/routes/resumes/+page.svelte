<script lang="ts">
	let resumes: any[] = [];
	let loading = false;
	let message = '';

	async function loadResumes() {
		loading = true;
		try {
			const response = await fetch('http://localhost:2132/resumes');
			if (response.ok) {
				const data = await response.json();
				resumes = data.resumes || [];
			} else {
				message = 'Failed to load resumes';
			}
		} catch (error) {
			message = 'Error loading resumes: ' + error;
		}
		loading = false;
	}

	// Load resumes when component mounts
	loadResumes();
</script>

<svelte:head>
	<title>Resumes - Resume Refactor</title>
</svelte:head>

<h1>Your Resumes</h1>

{#if loading}
	<p>Loading resumes...</p>
{:else if message}
	<div class="message error">{message}</div>
{:else if resumes.length === 0}
	<div class="empty-state">
		<h2>No resumes uploaded yet</h2>
		<p>Go to the <a href="/">home page</a> to upload your first resume.</p>
	</div>
{:else}
	<div class="resumes-grid">
		{#each resumes as resume}
			<div class="resume-card">
				<h3>{resume.filename || 'Untitled Resume'}</h3>
				<p><strong>ID:</strong> {resume.id}</p>
				<p><strong>Uploaded:</strong> {new Date(resume.created_at).toLocaleDateString()}</p>
				{#if resume.text_content}
					<details>
						<summary>Preview</summary>
						<div class="preview">
							{resume.text_content.substring(0, 200)}...
						</div>
					</details>
				{/if}
			</div>
		{/each}
	</div>
{/if}

<div class="actions">
	<a href="/" class="button">Upload New Resume</a>
	<button on:click={loadResumes}>Refresh</button>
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

	.resumes-grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
		gap: 1rem;
		margin: 2rem 0;
	}

	.resume-card {
		border: 1px solid #ddd;
		border-radius: 8px;
		padding: 1rem;
		background: white;
	}

	.resume-card h3 {
		margin-top: 0;
		color: #333;
	}

	.resume-card p {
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