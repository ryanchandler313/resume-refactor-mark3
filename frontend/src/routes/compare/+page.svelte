<script lang="ts">
	let resumes: any[] = [];
	let jobs: any[] = [];
	let selectedResume = '';
	let selectedJob = '';
	let comparison: any = null;
	let comparing = false;
	let message = '';

	async function loadData() {
		try {
			// Load resumes
			const resumeResponse = await fetch('http://localhost:2132/resumes');
			if (resumeResponse.ok) {
				const resumeData = await resumeResponse.json();
				resumes = resumeData.resumes || [];
			}

			// Load job descriptions
			const jobResponse = await fetch('http://localhost:2132/jobs');
			if (jobResponse.ok) {
				const jobData = await jobResponse.json();
				jobs = jobData.jobs || [];
			}
		} catch (error) {
			message = 'Error loading data: ' + error;
		}
	}

	async function compareResumeJob() {
		if (!selectedResume || !selectedJob) {
			message = 'Please select both a resume and job description';
			return;
		}

		comparing = true;
		message = '';

		try {
			const response = await fetch(`http://localhost:2132/compare/${selectedResume}/${selectedJob}`, {
				method: 'POST'
			});

			if (response.ok) {
				const result = await response.json();
				comparison = result.comparison;
				message = 'Comparison completed successfully!';
			} else {
				const errorData = await response.json();
				message = 'Comparison failed: ' + (errorData.error || 'Unknown error');
			}
		} catch (error) {
			message = 'Comparison error: ' + error;
		}

		comparing = false;
	}

	// Load data when component mounts
	loadData();
</script>

<svelte:head>
	<title>Compare - Resume Refactor</title>
</svelte:head>

<h1>Resume-Job Comparison</h1>

<div class="selection-section">
	<div class="selector">
		<h2>Select Resume</h2>
		<select bind:value={selectedResume}>
			<option value="">Choose a resume...</option>
			{#each resumes as resume}
				<option value={resume.id}>{resume.filename}</option>
			{/each}
		</select>
	</div>

	<div class="selector">
		<h2>Select Job Description</h2>
		<select bind:value={selectedJob}>
			<option value="">Choose a job description...</option>
			{#each jobs as job}
				<option value={job.id}>{job.filename}</option>
			{/each}
		</select>
	</div>
</div>

<div class="compare-section">
	<button on:click={compareResumeJob} disabled={comparing || !selectedResume || !selectedJob}>
		{comparing ? 'Comparing...' : 'Compare Resume & Job'}
	</button>
</div>

{#if message}
	<div class="message" class:error={message.includes('error') || message.includes('failed')}>
		{message}
	</div>
{/if}

{#if comparison}
	<div class="results-section">
		<h2>Comparison Results</h2>
		
		<div class="comparison-header">
			<p><strong>Resume:</strong> {comparison.resume_filename}</p>
			<p><strong>Job:</strong> {comparison.job_filename}</p>
		</div>

		<div class="match-scores">
			<h3>Match Scores</h3>
			<div class="scores-grid">
				<div class="score-item">
					<div class="score-label">Overall Match</div>
					<div class="score-value" class:good={comparison.match_score.overall_score >= 70} class:medium={comparison.match_score.overall_score >= 50 && comparison.match_score.overall_score < 70} class:poor={comparison.match_score.overall_score < 50}>
						{comparison.match_score.overall_score}%
					</div>
				</div>
				<div class="score-item">
					<div class="score-label">Technical Skills</div>
					<div class="score-value">{comparison.match_score.technical_skills_score}%</div>
				</div>
				<div class="score-item">
					<div class="score-label">Experience</div>
					<div class="score-value">{comparison.match_score.experience_score}%</div>
				</div>
				<div class="score-item">
					<div class="score-label">Education</div>
					<div class="score-value">{comparison.match_score.education_score}%</div>
				</div>
			</div>
		</div>

		<div class="skills-section">
			<div class="skills-column">
				<h3>Matching Skills</h3>
				{#if comparison.matching_skills.length > 0}
					<ul class="skills-list matching">
						{#each comparison.matching_skills as skill}
							<li>{skill}</li>
						{/each}
					</ul>
				{:else}
					<p class="no-skills">No matching skills found</p>
				{/if}
			</div>

			<div class="skills-column">
				<h3>Missing Skills</h3>
				{#if comparison.missing_skills.length > 0}
					<ul class="skills-list missing">
						{#each comparison.missing_skills as skill}
							<li>{skill}</li>
						{/each}
					</ul>
				{:else}
					<p class="no-skills">No missing skills identified</p>
				{/if}
			</div>
		</div>

		{#if comparison.recommendations.length > 0}
			<div class="recommendations">
				<h3>Recommendations</h3>
				<ul>
					{#each comparison.recommendations as rec}
						<li>{rec}</li>
					{/each}
				</ul>
			</div>
		{/if}

		<details class="raw-data">
			<summary>View Raw Data</summary>
			<pre>{JSON.stringify(comparison, null, 2)}</pre>
		</details>
	</div>
{/if}

<div class="info-section">
	<h3>How to use:</h3>
	<ol>
		<li>Upload a resume and job description from the <a href="/">home page</a></li>
		<li>Select them from the dropdowns above</li>
		<li>Click "Compare" to get AI-powered matching analysis</li>
	</ol>
	<p><em>The comparison uses keyword matching to analyze technical skills overlap between your resume and job requirements.</em></p>
</div>

<style>
	h1 {
		text-align: center;
		margin-bottom: 2rem;
	}

	.selection-section {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 2rem;
		margin-bottom: 2rem;
	}

	.selector {
		padding: 1rem;
		border: 1px solid #ddd;
		border-radius: 8px;
	}

	.selector h2 {
		margin-top: 0;
		margin-bottom: 1rem;
	}

	select {
		width: 100%;
		padding: 0.5rem;
		border: 1px solid #ccc;
		border-radius: 4px;
		font-size: 1rem;
	}

	.compare-section {
		text-align: center;
		margin: 2rem 0;
	}

	button {
		padding: 1rem 2rem;
		background: #007acc;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 1.1rem;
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

	.message.error {
		background: #ffeaea;
		border-color: #f44336;
	}

	.results-section {
		margin-top: 2rem;
		padding: 2rem;
		border: 1px solid #ddd;
		border-radius: 8px;
		background: white;
	}

	.comparison-header {
		background: #f9f9f9;
		padding: 1rem;
		border-radius: 4px;
		margin-bottom: 2rem;
	}

	.comparison-header p {
		margin: 0.5rem 0;
	}

	.match-scores {
		margin-bottom: 2rem;
	}

	.scores-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
		gap: 1rem;
		margin-top: 1rem;
	}

	.score-item {
		text-align: center;
		padding: 1rem;
		border: 1px solid #eee;
		border-radius: 8px;
	}

	.score-label {
		font-size: 0.9rem;
		color: #666;
		margin-bottom: 0.5rem;
	}

	.score-value {
		font-size: 1.5rem;
		font-weight: bold;
		color: #333;
	}

	.score-value.good {
		color: #4caf50;
	}

	.score-value.medium {
		color: #ff9800;
	}

	.score-value.poor {
		color: #f44336;
	}

	.skills-section {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 2rem;
		margin-bottom: 2rem;
	}

	.skills-column h3 {
		margin-bottom: 1rem;
	}

	.skills-list {
		list-style: none;
		padding: 0;
	}

	.skills-list li {
		padding: 0.5rem;
		margin: 0.25rem 0;
		border-radius: 4px;
		font-weight: 500;
	}

	.skills-list.matching li {
		background: #e8f5e8;
		color: #2e7d32;
		border-left: 4px solid #4caf50;
	}

	.skills-list.missing li {
		background: #ffeaea;
		color: #c62828;
		border-left: 4px solid #f44336;
	}

	.no-skills {
		color: #666;
		font-style: italic;
		padding: 1rem;
		text-align: center;
		background: #f9f9f9;
		border-radius: 4px;
	}

	.recommendations {
		margin-bottom: 2rem;
		padding: 1rem;
		background: #f0f8ff;
		border-radius: 8px;
		border-left: 4px solid #2196f3;
	}

	.recommendations h3 {
		margin-top: 0;
		color: #1976d2;
	}

	.recommendations ul {
		margin-bottom: 0;
	}

	.recommendations li {
		margin: 0.5rem 0;
	}

	.raw-data {
		margin-top: 2rem;
		border: 1px solid #eee;
		border-radius: 4px;
	}

	.raw-data summary {
		padding: 1rem;
		cursor: pointer;
		background: #f9f9f9;
		border-radius: 4px;
	}

	.raw-data pre {
		margin: 0;
		padding: 1rem;
		font-size: 0.8rem;
		overflow-x: auto;
		background: #f5f5f5;
	}

	.info-section {
		margin-top: 3rem;
		padding: 1rem;
		background: #f9f9f9;
		border-radius: 8px;
	}

	.info-section h3 {
		margin-top: 0;
	}

	.info-section a {
		color: #007acc;
		text-decoration: none;
	}

	.info-section a:hover {
		text-decoration: underline;
	}

	@media (max-width: 768px) {
		.selection-section {
			grid-template-columns: 1fr;
		}
	}
</style>