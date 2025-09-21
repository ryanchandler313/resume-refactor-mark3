<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	
	interface ImprovedResume {
		id: string;
		original_resume_id: string;
		job_id: string;
		applied_improvements: { [key: string]: string };
		improved_content: {
			personal_info: {
				name: string;
				email: string;
				phone: string;
				address: {
					city: string;
					state: string;
					country: string;
				};
				linkedin?: string;
				github?: string;
			};
			summary: string;
			experience: Array<{
				company: string;
				position: string;
				start_date: string;
				end_date?: string;
				location: string;
				description: string;
				achievements: string[];
				technologies: string[];
			}>;
			skills: Array<{
				name: string;
				category: string;
				proficiency_level: string;
			}>;
			education: Array<{
				institution: string;
				degree: string;
				field_of_study: string;
				graduation_date: string;
			}>;
		};
		improvement_score: number;
		created_at: string;
	}
	
	let resumeId = '';
	let resumeData: ImprovedResume | null = null;
	let editMode = false;
	let loading = true;
	let error = '';
	let downloadingPdf = false;
	
	onMount(() => {
		const urlParams = new URLSearchParams(window.location.search);
		resumeId = urlParams.get('id') || '';
		
		if (!resumeId) {
			error = 'Missing resume ID';
			loading = false;
			return;
		}
		
		loadResumeData();
	});
	
	async function loadResumeData() {
		try {
			const response = await fetch(`http://localhost:2132/improved-resume/${resumeId}`);
			
			if (!response.ok) {
				throw new Error('Failed to load resume data');
			}
			
			const result = await response.json();
			resumeData = result.improved_resume;
			loading = false;
		} catch (err) {
			error = 'Failed to load resume data: ' + err;
			loading = false;
		}
	}
	
	async function downloadPdf() {
		if (!resumeData) return;
		
		downloadingPdf = true;
		try {
			const response = await fetch(`http://localhost:2132/generate-pdf/${resumeData.id}`, {
				method: 'POST'
			});
			
			if (!response.ok) {
				throw new Error('Failed to generate PDF');
			}
			
			const result = await response.json();
			
			// In a real implementation, this would trigger an actual PDF download
			alert(`PDF generated! In production, this would download: ${result.filename}`);
			
		} catch (err) {
			error = 'Failed to generate PDF: ' + err;
		} finally {
			downloadingPdf = false;
		}
	}
	
	function toggleEditMode() {
		editMode = !editMode;
	}
	
	function saveChanges() {
		// In production, this would save changes to the backend
		editMode = false;
		alert('Changes saved! (In production, this would persist the changes)');
	}
	
	function formatDate(dateString: string): string {
		if (!dateString) return 'Present';
		const [year, month] = dateString.split('-');
		const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
		return `${months[parseInt(month) - 1]} ${year}`;
	}
	
	function groupSkillsByCategory(skills: any[]) {
		const grouped: { [key: string]: any[] } = {};
		skills.forEach(skill => {
			const category = skill.category.replace('_', ' ').toUpperCase();
			if (!grouped[category]) {
				grouped[category] = [];
			}
			grouped[category].push(skill);
		});
		return grouped;
	}
</script>

<svelte:head>
	<title>Resume Preview</title>
</svelte:head>

{#if loading}
	<div class="loading">
		<h2>Loading resume preview...</h2>
		<div class="spinner"></div>
	</div>
{:else if error}
	<div class="error">
		<h2>Error</h2>
		<p>{error}</p>
		<button on:click={() => history.back()}>Go Back</button>
	</div>
{:else if resumeData}
	<div class="resume-preview">
		<!-- Action Bar -->
		<div class="action-bar">
			<div class="improvement-score">
				<span class="score-label">Improvement Score:</span>
				<span class="score-value">+{resumeData.improvement_score}%</span>
			</div>
			<div class="actions">
				<button class="btn secondary" on:click={toggleEditMode}>
					{editMode ? 'Cancel Edit' : 'Edit Resume'}
				</button>
				{#if editMode}
					<button class="btn primary" on:click={saveChanges}>
						Save Changes
					</button>
				{:else}
					<button 
						class="btn primary" 
						disabled={downloadingPdf}
						on:click={downloadPdf}>
						{downloadingPdf ? 'Generating PDF...' : 'Download PDF'}
					</button>
				{/if}
			</div>
		</div>

		<!-- Resume Content -->
		<div class="resume-container">
			<div class="resume-content" class:edit-mode={editMode}>
				<!-- Header -->
				<header class="resume-header">
					<h1 class="name" contenteditable={editMode}>
						{resumeData.improved_content.personal_info.name}
					</h1>
					<div class="contact-info">
						<div class="contact-item" contenteditable={editMode}>
							{resumeData.improved_content.personal_info.email}
						</div>
						<div class="contact-item" contenteditable={editMode}>
							{resumeData.improved_content.personal_info.phone}
						</div>
						<div class="contact-item" contenteditable={editMode}>
							{resumeData.improved_content.personal_info.address.city}, {resumeData.improved_content.personal_info.address.state}
						</div>
						{#if resumeData.improved_content.personal_info.linkedin}
							<div class="contact-item" contenteditable={editMode}>
								{resumeData.improved_content.personal_info.linkedin}
							</div>
						{/if}
						{#if resumeData.improved_content.personal_info.github}
							<div class="contact-item" contenteditable={editMode}>
								{resumeData.improved_content.personal_info.github}
							</div>
						{/if}
					</div>
				</header>

				<!-- Summary -->
				<section class="resume-section">
					<h2 class="section-title">Professional Summary</h2>
					<p class="summary" contenteditable={editMode}>
						{resumeData.improved_content.summary}
					</p>
				</section>

				<!-- Experience -->
				<section class="resume-section">
					<h2 class="section-title">Professional Experience</h2>
					{#each resumeData.improved_content.experience as job}
						<div class="experience-item">
							<div class="job-header">
								<h3 class="job-title" contenteditable={editMode}>{job.position}</h3>
								<div class="job-meta">
									<span class="company" contenteditable={editMode}>{job.company}</span>
									<span class="location" contenteditable={editMode}>{job.location}</span>
									<span class="dates">
										{formatDate(job.start_date)} - {job.end_date ? formatDate(job.end_date) : 'Present'}
									</span>
								</div>
							</div>
							<p class="job-description" contenteditable={editMode}>
								{job.description}
							</p>
							<ul class="achievements">
								{#each job.achievements as achievement}
									<li contenteditable={editMode}>{achievement}</li>
								{/each}
							</ul>
							<div class="technologies">
								<span class="tech-label">Technologies:</span>
								{#each job.technologies as tech}
									<span class="tech-tag" contenteditable={editMode}>{tech}</span>
								{/each}
							</div>
						</div>
					{/each}
				</section>

				<!-- Skills -->
				<section class="resume-section">
					<h2 class="section-title">Technical Skills</h2>
					{#each Object.entries(groupSkillsByCategory(resumeData.improved_content.skills)) as [category, skills]}
						<div class="skills-category">
							<h4 class="skills-category-title">{category}</h4>
							<div class="skills-list">
								{#each skills as skill}
									<span class="skill-tag skill-{skill.proficiency_level}" contenteditable={editMode}>
										{skill.name}
									</span>
								{/each}
							</div>
						</div>
					{/each}
				</section>

				<!-- Education -->
				<section class="resume-section">
					<h2 class="section-title">Education</h2>
					{#each resumeData.improved_content.education as edu}
						<div class="education-item">
							<h3 class="degree" contenteditable={editMode}>
								{edu.degree} in {edu.field_of_study}
							</h3>
							<div class="education-meta">
								<span class="institution" contenteditable={editMode}>{edu.institution}</span>
								<span class="graduation-date">{formatDate(edu.graduation_date)}</span>
							</div>
						</div>
					{/each}
				</section>
			</div>
		</div>

		<!-- Applied Improvements Summary -->
		<div class="improvements-summary">
			<h3>Applied Improvements</h3>
			<div class="improvements-count">
				{Object.keys(resumeData.applied_improvements).length} improvements applied
			</div>
			<details class="improvements-details">
				<summary>View improvement details</summary>
				<div class="improvements-list">
					{#each Object.entries(resumeData.applied_improvements) as [improvementId, text]}
						<div class="improvement-item">
							<strong>{improvementId}:</strong>
							<p>{text}</p>
						</div>
					{/each}
				</div>
			</details>
		</div>
	</div>
{/if}

<style>
	.loading {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		min-height: 50vh;
	}
	
	.spinner {
		width: 40px;
		height: 40px;
		border: 4px solid #f3f3f3;
		border-top: 4px solid #007acc;
		border-radius: 50%;
		animation: spin 1s linear infinite;
	}
	
	@keyframes spin {
		0% { transform: rotate(0deg); }
		100% { transform: rotate(360deg); }
	}
	
	.error {
		text-align: center;
		padding: 2rem;
		color: #d32f2f;
	}
	
	.resume-preview {
		max-width: 900px;
		margin: 0 auto;
		padding: 1rem;
	}
	
	.action-bar {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1rem;
		background: #f8f9fa;
		border-radius: 8px;
		margin-bottom: 2rem;
	}
	
	.improvement-score {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}
	
	.score-label {
		font-weight: 500;
		color: #666;
	}
	
	.score-value {
		font-size: 1.2rem;
		font-weight: bold;
		color: #4caf50;
		background: #e8f5e8;
		padding: 0.25rem 0.75rem;
		border-radius: 12px;
	}
	
	.actions {
		display: flex;
		gap: 1rem;
	}
	
	.btn {
		padding: 0.75rem 1.5rem;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-weight: bold;
		transition: background-color 0.2s;
	}
	
	.btn.primary {
		background: #007acc;
		color: white;
	}
	
	.btn.primary:hover:not(:disabled) {
		background: #005f99;
	}
	
	.btn.secondary {
		background: #f5f5f5;
		color: #333;
		border: 1px solid #ddd;
	}
	
	.btn.secondary:hover {
		background: #e0e0e0;
	}
	
	.btn:disabled {
		background: #ccc;
		color: #666;
		cursor: not-allowed;
	}
	
	.resume-container {
		background: white;
		box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
		border-radius: 8px;
		overflow: hidden;
		margin-bottom: 2rem;
	}
	
	.resume-content {
		padding: 3rem;
		font-family: 'Arial', sans-serif;
		line-height: 1.6;
		color: #333;
	}
	
	.resume-content.edit-mode {
		background: #fafafa;
	}
	
	.resume-content.edit-mode [contenteditable] {
		background: white;
		border: 1px dashed #007acc;
		padding: 0.25rem;
		border-radius: 2px;
	}
	
	.resume-content.edit-mode [contenteditable]:focus {
		outline: 2px solid #007acc;
		border-style: solid;
	}
	
	.resume-header {
		text-align: center;
		margin-bottom: 2rem;
		padding-bottom: 1rem;
		border-bottom: 2px solid #007acc;
	}
	
	.name {
		font-size: 2.5rem;
		font-weight: bold;
		color: #333;
		margin: 0 0 1rem 0;
	}
	
	.contact-info {
		display: flex;
		justify-content: center;
		flex-wrap: wrap;
		gap: 1rem;
		color: #666;
	}
	
	.contact-item {
		padding: 0.25rem 0.5rem;
	}
	
	.resume-section {
		margin-bottom: 2rem;
	}
	
	.section-title {
		font-size: 1.3rem;
		font-weight: bold;
		color: #007acc;
		margin: 0 0 1rem 0;
		padding-bottom: 0.5rem;
		border-bottom: 1px solid #e0e0e0;
	}
	
	.summary {
		font-size: 1.1rem;
		margin: 0;
		text-align: justify;
	}
	
	.experience-item {
		margin-bottom: 2rem;
		page-break-inside: avoid;
	}
	
	.job-header {
		margin-bottom: 0.5rem;
	}
	
	.job-title {
		font-size: 1.2rem;
		font-weight: bold;
		color: #333;
		margin: 0 0 0.25rem 0;
	}
	
	.job-meta {
		display: flex;
		gap: 1rem;
		color: #666;
		font-size: 0.95rem;
		flex-wrap: wrap;
	}
	
	.company {
		font-weight: 500;
	}
	
	.job-description {
		margin: 0.75rem 0;
		font-size: 1rem;
	}
	
	.achievements {
		margin: 0.75rem 0;
		padding-left: 1.25rem;
	}
	
	.achievements li {
		margin-bottom: 0.25rem;
	}
	
	.technologies {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		align-items: center;
		margin-top: 0.75rem;
	}
	
	.tech-label {
		font-weight: 500;
		color: #666;
		font-size: 0.9rem;
	}
	
	.tech-tag {
		background: #e3f2fd;
		color: #1976d2;
		padding: 0.2rem 0.5rem;
		border-radius: 12px;
		font-size: 0.8rem;
		font-weight: 500;
	}
	
	.skills-category {
		margin-bottom: 1rem;
	}
	
	.skills-category-title {
		font-size: 1rem;
		font-weight: 600;
		color: #333;
		margin: 0 0 0.5rem 0;
	}
	
	.skills-list {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	
	.skill-tag {
		padding: 0.3rem 0.8rem;
		border-radius: 15px;
		font-size: 0.9rem;
		font-weight: 500;
	}
	
	.skill-tag.skill-expert {
		background: #1b5e20;
		color: white;
	}
	
	.skill-tag.skill-advanced {
		background: #2e7d32;
		color: white;
	}
	
	.skill-tag.skill-intermediate {
		background: #388e3c;
		color: white;
	}
	
	.skill-tag.skill-beginner {
		background: #66bb6a;
		color: white;
	}
	
	.education-item {
		margin-bottom: 1rem;
	}
	
	.degree {
		font-size: 1.1rem;
		font-weight: 600;
		color: #333;
		margin: 0 0 0.25rem 0;
	}
	
	.education-meta {
		display: flex;
		justify-content: space-between;
		color: #666;
		font-size: 0.95rem;
	}
	
	.improvements-summary {
		background: #f8f9fa;
		padding: 1.5rem;
		border-radius: 8px;
		border-left: 4px solid #4caf50;
	}
	
	.improvements-summary h3 {
		margin: 0 0 1rem 0;
		color: #333;
	}
	
	.improvements-count {
		font-size: 1.1rem;
		color: #4caf50;
		font-weight: 600;
		margin-bottom: 1rem;
	}
	
	.improvements-details summary {
		cursor: pointer;
		color: #007acc;
		font-weight: 500;
	}
	
	.improvements-list {
		margin-top: 1rem;
		max-height: 300px;
		overflow-y: auto;
	}
	
	.improvement-item {
		background: white;
		padding: 1rem;
		border-radius: 4px;
		margin-bottom: 0.5rem;
		border-left: 3px solid #4caf50;
	}
	
	.improvement-item strong {
		color: #007acc;
		display: block;
		margin-bottom: 0.5rem;
	}
	
	.improvement-item p {
		margin: 0;
		color: #666;
		font-size: 0.95rem;
		line-height: 1.4;
	}
	
	@media print {
		.action-bar,
		.improvements-summary {
			display: none;
		}
		
		.resume-container {
			box-shadow: none;
			margin: 0;
		}
		
		.resume-content {
			padding: 1rem;
		}
		
		.resume-content.edit-mode [contenteditable] {
			border: none;
			background: transparent;
		}
	}
	
	@media (max-width: 768px) {
		.resume-preview {
			padding: 0.5rem;
		}
		
		.action-bar {
			flex-direction: column;
			gap: 1rem;
			align-items: stretch;
		}
		
		.actions {
			justify-content: center;
		}
		
		.resume-content {
			padding: 1.5rem;
		}
		
		.name {
			font-size: 2rem;
		}
		
		.contact-info {
			flex-direction: column;
			gap: 0.5rem;
		}
		
		.job-meta {
			flex-direction: column;
			gap: 0.25rem;
		}
		
		.education-meta {
			flex-direction: column;
		}
	}
</style>