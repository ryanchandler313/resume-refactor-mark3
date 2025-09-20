<script lang="ts">
	let resumeFile: FileList;
	let jobFile: FileList;
	let uploading = false;
	let message = '';

	async function uploadResume() {
		if (!resumeFile || resumeFile.length === 0) return;
		
		uploading = true;
		const formData = new FormData();
		formData.append('file', resumeFile[0]);

		try {
			const response = await fetch('http://localhost:2132/upload/resume', {
				method: 'POST',
				body: formData
			});
			
			if (response.ok) {
				const result = await response.json();
				message = `Resume uploaded successfully! ID: ${result.resume_id}`;
			} else {
				message = 'Upload failed';
			}
		} catch (error) {
			message = 'Upload error: ' + error;
		}
		
		uploading = false;
	}

	async function uploadJob() {
		if (!jobFile || jobFile.length === 0) return;
		
		uploading = true;
		const formData = new FormData();
		formData.append('file', jobFile[0]);

		try {
			const response = await fetch('http://localhost:2132/upload/job', {
				method: 'POST',
				body: formData
			});
			
			if (response.ok) {
				const result = await response.json();
				message = `Job description uploaded successfully! ID: ${result.job_id}`;
			} else {
				message = 'Upload failed';
			}
		} catch (error) {
			message = 'Upload error: ' + error;
		}
		
		uploading = false;
	}
</script>

<svelte:head>
	<title>Resume Refactor</title>
</svelte:head>

<h1>Resume Refactor Tool</h1>

<div class="upload-section">
	<h2>Upload Resume</h2>
	<input type="file" bind:files={resumeFile} accept=".pdf,.docx,.txt" />
	<button on:click={uploadResume} disabled={uploading}>
		{uploading ? 'Uploading...' : 'Upload Resume'}
	</button>
</div>

<div class="upload-section">
	<h2>Upload Job Description</h2>
	<input type="file" bind:files={jobFile} accept=".pdf,.docx,.txt" />
	<button on:click={uploadJob} disabled={uploading}>
		{uploading ? 'Uploading...' : 'Upload Job Description'}
	</button>
</div>

{#if message}
	<div class="message">{message}</div>
{/if}

<style>
	h1 {
		text-align: center;
		margin-bottom: 2rem;
	}
	
	.upload-section {
		margin: 2rem 0;
		padding: 1rem;
		border: 1px solid #ddd;
		border-radius: 8px;
	}
	
	.upload-section h2 {
		margin-top: 0;
	}
	
	input[type="file"] {
		margin: 1rem 0;
		display: block;
	}
	
	button {
		padding: 0.5rem 1rem;
		background: #007acc;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
	}
	
	button:disabled {
		background: #ccc;
		cursor: not-allowed;
	}
	
	.message {
		margin: 1rem 0;
		padding: 1rem;
		background: #e8f5e8;
		border: 1px solid #4caf50;
		border-radius: 4px;
	}
</style>