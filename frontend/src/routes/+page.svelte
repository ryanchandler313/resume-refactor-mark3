<script lang="ts">
	import { goto } from '$app/navigation';
	
	let resumeFile: FileList;
	let jobFile: FileList;
	let uploadingResume = false;
	let uploadingJob = false;
	let message = '';
	let resumeId = '';
	let jobId = '';
	let uploadedResumes: any[] = [];
	let uploadedJobs: any[] = [];
	
	// Debug JSON functionality
	let showResumeJson = false;
	let showJobJson = false;
	let resumeJsonData: any = null;
	let jobJsonData: any = null;
	let loadingJson = false;

	async function loadExistingData() {
		try {
			const [resumesResponse, jobsResponse] = await Promise.all([
				fetch('http://localhost:2132/resumes'),
				fetch('http://localhost:2132/jobs')
			]);
			
			if (resumesResponse.ok && jobsResponse.ok) {
				const resumesData = await resumesResponse.json();
				const jobsData = await jobsResponse.json();
				uploadedResumes = resumesData.resumes || [];
				uploadedJobs = jobsData.jobs || [];
			}
		} catch (error) {
			console.error('Failed to load existing data:', error);
		}
	}

	async function uploadResume() {
		if (!resumeFile || resumeFile.length === 0) return;
		
		uploadingResume = true;
		const formData = new FormData();
		formData.append('file', resumeFile[0]);

		try {
			const response = await fetch('http://localhost:2132/upload/resume', {
				method: 'POST',
				body: formData
			});
			
			if (response.ok) {
				const result = await response.json();
				resumeId = result.resume_id;
				message = `Resume uploaded successfully!`;
				await loadExistingData();
			} else {
				message = 'Upload failed';
			}
		} catch (error) {
			message = 'Upload error: ' + error;
		}
		
		uploadingResume = false;
	}

	async function uploadJob() {
		if (!jobFile || jobFile.length === 0) return;
		
		uploadingJob = true;
		const formData = new FormData();
		formData.append('file', jobFile[0]);

		try {
			const response = await fetch('http://localhost:2132/upload/job', {
				method: 'POST',
				body: formData
			});
			
			if (response.ok) {
				const result = await response.json();
				jobId = result.job_id;
				message = `Job description uploaded successfully!`;
				await loadExistingData();
			} else {
				message = 'Upload failed';
			}
		} catch (error) {
			message = 'Upload error: ' + error;
		}
		
		uploadingJob = false;
	}

	function startImprovement() {
		if (!resumeId || !jobId) {
			alert('Please upload both a resume and job description first');
			return;
		}
		goto(`/improve?resume=${resumeId}&job=${jobId}`);
	}

	function useExistingFiles(selectedResumeId: string, selectedJobId: string) {
		resumeId = selectedResumeId;
		jobId = selectedJobId;
		message = 'Ready to start improvement process!';
	}

	async function viewResumeJson() {
		if (!resumeId) return;
		
		loadingJson = true;
		try {
			const response = await fetch(`http://localhost:2132/debug/resume/${resumeId}`);
			if (response.ok) {
				resumeJsonData = await response.json();
				showResumeJson = true;
			} else {
				alert('Failed to load resume JSON data');
			}
		} catch (error) {
			alert('Error loading resume JSON: ' + error);
		}
		loadingJson = false;
	}

	async function viewJobJson() {
		if (!jobId) return;
		
		loadingJson = true;
		try {
			const response = await fetch(`http://localhost:2132/debug/job/${jobId}`);
			if (response.ok) {
				jobJsonData = await response.json();
				showJobJson = true;
			} else {
				alert('Failed to load job JSON data');
			}
		} catch (error) {
			alert('Error loading job JSON: ' + error);
		}
		loadingJson = false;
	}

	function closeJsonModal() {
		showResumeJson = false;
		showJobJson = false;
		resumeJsonData = null;
		jobJsonData = null;
	}

	function downloadJson(data: any, filename: string) {
		const jsonString = JSON.stringify(data, null, 2);
		const blob = new Blob([jsonString], { type: 'application/json' });
		const url = URL.createObjectURL(blob);
		const a = document.createElement('a');
		a.href = url;
		a.download = filename;
		document.body.appendChild(a);
		a.click();
		document.body.removeChild(a);
		URL.revokeObjectURL(url);
	}

	// Load existing data on component mount
	loadExistingData();
</script>

<svelte:head>
	<title>Resume Refactor</title>
</svelte:head>

<div class="hero-section">
	<h1>Resume Refactor Tool</h1>
	<p class="hero-subtitle">
		Get a guided, step-by-step experience to improve your resume for any job description
	</p>
</div>

<div class="main-content">
	<!-- Features Section -->
	<div class="features-section">
		<h3>What you'll get:</h3>
		<div class="features-grid">
			<div class="feature-card">
				<div class="feature-icon">📊</div>
				<h4>Step-by-Step Analysis</h4>
				<p>Get guided through each improvement opportunity with clear explanations and impact scores</p>
			</div>
			<div class="feature-card">
				<div class="feature-icon">✍️</div>
				<h4>Multiple Phrasing Options</h4>
				<p>Choose from professional, action-oriented, or metrics-focused writing styles for each section</p>
			</div>
			<div class="feature-card">
				<div class="feature-icon">📈</div>
				<h4>Real-Time Progress</h4>
				<p>See your match score improve in real-time as you apply each suggested enhancement</p>
			</div>
			<div class="feature-card">
				<div class="feature-icon">🎯</div>
				<h4>ATS Optimization</h4>
				<p>Ensure your resume passes through Applicant Tracking Systems with keyword optimization</p>
			</div>
			<div class="feature-card">
				<div class="feature-icon">📄</div>
				<h4>Professional PDF Export</h4>
				<p>Download a beautifully formatted, ATS-compliant PDF of your improved resume</p>
			</div>
			<div class="feature-card">
				<div class="feature-icon">🔒</div>
				<h4>No Fake Information</h4>
				<p>All suggestions are based on your existing experience - we never invent or fabricate details</p>
			</div>
		</div>
	</div>

	<!-- Upload Section -->
	<div class="upload-grid">
		<div class="upload-section">
			<h2>📄 Upload Resume</h2>
			<input type="file" bind:files={resumeFile} accept=".pdf,.docx,.txt" />
			<button class="upload-btn" on:click={uploadResume} disabled={uploadingResume}>
				{uploadingResume ? 'Uploading...' : 'Upload Resume'}
			</button>
			{#if resumeId}
				<div class="success-indicator">✅ Resume uploaded successfully!</div>
				<button class="debug-btn" on:click={viewResumeJson} disabled={loadingJson}>
					{loadingJson ? 'Loading...' : '🔍 View JSON Structure'}
				</button>
			{/if}
		</div>

		<div class="upload-section">
			<h2>💼 Upload Job Description</h2>
			<input type="file" bind:files={jobFile} accept=".pdf,.docx,.txt" />
			<button class="upload-btn" on:click={uploadJob} disabled={uploadingJob}>
				{uploadingJob ? 'Uploading...' : 'Upload Job Description'}
			</button>
			{#if jobId}
				<div class="success-indicator">✅ Job description uploaded successfully!</div>
				<button class="debug-btn" on:click={viewJobJson} disabled={loadingJson}>
					{loadingJson ? 'Loading...' : '🔍 View JSON Structure'}
				</button>
			{/if}
		</div>
	</div>

	<!-- Start Improvement Button -->
	{#if resumeId && jobId}
		<div class="start-section">
			<button class="start-btn" on:click={startImprovement}>
				🚀 Start Resume Improvement Wizard
			</button>
			<p class="start-description">
				Get step-by-step guidance to improve your resume with multiple phrasing options and real-time progress tracking
			</p>
		</div>
	{/if}

	<!-- Or use existing files -->
	{#if uploadedResumes.length > 0 || uploadedJobs.length > 0}
		<div class="existing-files-section">
			<h3>Or choose from previously uploaded files:</h3>
			
			<div class="file-selection-grid">
				{#if uploadedResumes.length > 0}
					<div class="file-list">
						<h4>Resumes</h4>
						{#each uploadedResumes as resume}
							<div class="file-item" class:selected={resumeId === resume.id}>
								<span class="filename">{resume.filename}</span>
								<span class="file-date">{new Date(resume.created_at).toLocaleDateString()}</span>
								<div class="file-actions">
									<button 
										class="select-btn"
										class:selected={resumeId === resume.id}
										on:click={() => {resumeId = resume.id; message = 'Resume selected!';}}>
										{resumeId === resume.id ? '✓ Selected' : 'Select'}
									</button>
									<button 
										class="debug-file-btn"
										on:click={() => {resumeId = resume.id; viewResumeJson();}}
										disabled={loadingJson}>
										🔍
									</button>
								</div>
							</div>
						{/each}
					</div>
				{/if}

				{#if uploadedJobs.length > 0}
					<div class="file-list">
						<h4>Job Descriptions</h4>
						{#each uploadedJobs as job}
							<div class="file-item" class:selected={jobId === job.id}>
								<span class="filename">{job.filename}</span>
								<span class="file-date">{new Date(job.created_at).toLocaleDateString()}</span>
								<div class="file-actions">
									<button 
										class="select-btn"
										class:selected={jobId === job.id}
										on:click={() => {jobId = job.id; message = 'Job description selected!';}}>
										{jobId === job.id ? '✓ Selected' : 'Select'}
									</button>
									<button 
										class="debug-file-btn"
										on:click={() => {jobId = job.id; viewJobJson();}}
										disabled={loadingJson}>
										🔍
									</button>
								</div>
							</div>
						{/each}
					</div>
				{/if}
			</div>
			
			{#if resumeId && jobId}
				<div class="start-section">
					<button class="start-btn" on:click={startImprovement}>
						🚀 Start Resume Improvement Wizard
					</button>
				</div>
			{/if}
		</div>
	{/if}

	{#if message}
		<div class="message">{message}</div>
	{/if}
</div>

<!-- JSON Debug Modals -->
{#if showResumeJson && resumeJsonData}
	<div class="modal-overlay" on:click={closeJsonModal}>
		<div class="modal-content" on:click|stopPropagation>
			<div class="modal-header">
				<h3>📄 Resume JSON Structure</h3>
				<div class="modal-actions">
					<button class="download-btn" on:click={() => downloadJson(resumeJsonData, 'resume-debug.json')}>
						💾 Download JSON
					</button>
					<button class="close-btn" on:click={closeJsonModal}>✖</button>
				</div>
			</div>
			<div class="json-content">
				<pre>{JSON.stringify(resumeJsonData, null, 2)}</pre>
			</div>
		</div>
	</div>
{/if}

{#if showJobJson && jobJsonData}
	<div class="modal-overlay" on:click={closeJsonModal}>
		<div class="modal-content" on:click|stopPropagation>
			<div class="modal-header">
				<h3>💼 Job Description JSON Structure</h3>
				<div class="modal-actions">
					<button class="download-btn" on:click={() => downloadJson(jobJsonData, 'job-debug.json')}>
						💾 Download JSON
					</button>
					<button class="close-btn" on:click={closeJsonModal}>✖</button>
				</div>
			</div>
			<div class="json-content">
				<pre>{JSON.stringify(jobJsonData, null, 2)}</pre>
			</div>
		</div>
	</div>
{/if}

<style>
	.hero-section {
		text-align: center;
		padding: 3rem 1rem;
		background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
		color: white;
		margin-bottom: 2rem;
		border-radius: 12px;
	}
	
	.hero-section h1 {
		font-size: 3rem;
		margin: 0 0 1rem 0;
		font-weight: bold;
	}
	
	.hero-subtitle {
		font-size: 1.3rem;
		opacity: 0.9;
		max-width: 600px;
		margin: 0 auto;
		line-height: 1.4;
	}
	
	.main-content {
		max-width: 1200px;
		margin: 0 auto;
		padding: 0 1rem;
	}
	
	.upload-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 2rem;
		margin-bottom: 3rem;
	}
	
	.upload-section {
		padding: 2rem;
		border: 2px dashed #007acc;
		border-radius: 12px;
		text-align: center;
		background: #f8fafe;
		transition: all 0.3s ease;
	}
	
	.upload-section:hover {
		border-color: #005f99;
		background: #f0f7ff;
	}
	
	.upload-section h2 {
		margin: 0 0 1.5rem 0;
		color: #333;
		font-size: 1.5rem;
	}
	
	input[type="file"] {
		margin: 1rem 0;
		display: block;
		width: 100%;
		padding: 0.75rem;
		border: 1px solid #ddd;
		border-radius: 6px;
		background: white;
	}
	
	.upload-btn {
		padding: 0.75rem 2rem;
		background: #007acc;
		color: white;
		border: none;
		border-radius: 6px;
		cursor: pointer;
		font-weight: bold;
		font-size: 1rem;
		transition: background-color 0.2s;
		width: 100%;
	}
	
	.upload-btn:hover:not(:disabled) {
		background: #005f99;
	}
	
	.upload-btn:disabled {
		background: #ccc;
		cursor: not-allowed;
	}
	
	.success-indicator {
		margin-top: 1rem;
		color: #4caf50;
		font-weight: bold;
	}
	
	.start-section {
		text-align: center;
		padding: 3rem 2rem;
		background: linear-gradient(135deg, #4caf50 0%, #45a049 100%);
		border-radius: 12px;
		margin: 2rem 0;
		color: white;
	}
	
	.start-btn {
		padding: 1rem 3rem;
		background: white;
		color: #4caf50;
		border: none;
		border-radius: 8px;
		cursor: pointer;
		font-weight: bold;
		font-size: 1.3rem;
		transition: all 0.2s;
		margin-bottom: 1rem;
	}
	
	.start-btn:hover {
		transform: translateY(-2px);
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
	}
	
	.start-description {
		margin: 1rem 0 0 0;
		opacity: 0.9;
		font-size: 1.1rem;
	}
	
	.existing-files-section {
		margin: 3rem 0;
		padding: 2rem;
		background: #f8f9fa;
		border-radius: 12px;
	}
	
	.existing-files-section h3 {
		text-align: center;
		margin: 0 0 2rem 0;
		color: #333;
	}
	
	.file-selection-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 2rem;
	}
	
	.file-list h4 {
		margin: 0 0 1rem 0;
		color: #007acc;
		border-bottom: 2px solid #007acc;
		padding-bottom: 0.5rem;
	}
	
	.file-item {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: 1rem;
		background: white;
		border: 1px solid #e0e0e0;
		border-radius: 8px;
		margin-bottom: 0.5rem;
		transition: all 0.2s;
	}
	
	.file-actions {
		display: flex;
		gap: 0.5rem;
		align-items: center;
	}
	
	.file-item:hover {
		box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
	}
	
	.file-item.selected {
		border-color: #4caf50;
		background: #f1f8e9;
	}
	
	.filename {
		font-weight: 500;
		color: #333;
		flex: 1;
	}
	
	.file-date {
		color: #666;
		font-size: 0.9rem;
		margin: 0 1rem;
	}
	
	.select-btn {
		padding: 0.5rem 1rem;
		background: #007acc;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 0.9rem;
		transition: background-color 0.2s;
	}
	
	.select-btn:hover {
		background: #005f99;
	}
	
	.select-btn.selected {
		background: #4caf50;
	}
	
	.debug-file-btn {
		padding: 0.5rem;
		background: #6c757d;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 0.9rem;
		transition: background-color 0.2s;
		width: 2rem;
		height: 2rem;
		display: flex;
		align-items: center;
		justify-content: center;
	}
	
	.debug-file-btn:hover:not(:disabled) {
		background: #5a6268;
	}
	
	.debug-file-btn:disabled {
		background: #ccc;
		cursor: not-allowed;
	}
	
	.message {
		margin: 2rem 0;
		padding: 1rem;
		background: #e8f5e8;
		border: 1px solid #4caf50;
		border-radius: 8px;
		text-align: center;
		font-weight: 500;
	}
	
	.debug-btn {
		margin-top: 1rem;
		padding: 0.5rem 1rem;
		background: #6c757d;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 0.9rem;
		transition: background-color 0.2s;
		width: 100%;
	}
	
	.debug-btn:hover:not(:disabled) {
		background: #5a6268;
	}
	
	.debug-btn:disabled {
		background: #ccc;
		cursor: not-allowed;
	}
	
	.modal-overlay {
		position: fixed;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		background: rgba(0, 0, 0, 0.7);
		display: flex;
		justify-content: center;
		align-items: center;
		z-index: 1000;
	}
	
	.modal-content {
		background: white;
		border-radius: 12px;
		width: 90%;
		max-width: 800px;
		max-height: 80%;
		overflow: hidden;
		box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
	}
	
	.modal-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem 2rem;
		border-bottom: 1px solid #e0e0e0;
		background: #f8f9fa;
	}
	
	.modal-header h3 {
		margin: 0;
		color: #333;
		font-size: 1.3rem;
	}
	
	.modal-actions {
		display: flex;
		gap: 1rem;
		align-items: center;
	}
	
	.download-btn {
		padding: 0.5rem 1rem;
		background: #007acc;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 0.9rem;
		transition: background-color 0.2s;
	}
	
	.download-btn:hover {
		background: #005f99;
	}
	
	.close-btn {
		padding: 0.5rem;
		background: #dc3545;
		color: white;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-size: 1rem;
		width: 2rem;
		height: 2rem;
		display: flex;
		align-items: center;
		justify-content: center;
		transition: background-color 0.2s;
	}
	
	.close-btn:hover {
		background: #c82333;
	}
	
	.json-content {
		max-height: 60vh;
		overflow: auto;
		padding: 2rem;
	}
	
	.json-content pre {
		margin: 0;
		background: #f8f9fa;
		padding: 1.5rem;
		border-radius: 8px;
		font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
		font-size: 0.85rem;
		line-height: 1.4;
		color: #333;
		white-space: pre-wrap;
		word-wrap: break-word;
	}
	
	.features-section {
		margin: 4rem 0;
		padding: 3rem 2rem;
		background: white;
		border-radius: 12px;
		box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
	}
	
	.features-section h3 {
		text-align: center;
		margin: 0 0 3rem 0;
		font-size: 2rem;
		color: #333;
	}
	
	.features-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 2rem;
	}
	
	.feature-card {
		text-align: center;
		padding: 2rem 1rem;
		border: 1px solid #e0e0e0;
		border-radius: 12px;
		transition: all 0.3s ease;
	}
	
	.feature-card:hover {
		transform: translateY(-4px);
		box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
		border-color: #007acc;
	}
	
	.feature-icon {
		font-size: 3rem;
		margin-bottom: 1rem;
	}
	
	.feature-card h4 {
		margin: 0 0 1rem 0;
		color: #333;
		font-size: 1.3rem;
	}
	
	.feature-card p {
		color: #666;
		line-height: 1.5;
		margin: 0;
	}
	
	@media (max-width: 768px) {
		.hero-section h1 {
			font-size: 2rem;
		}
		
		.hero-subtitle {
			font-size: 1.1rem;
		}
		
		.upload-grid {
			grid-template-columns: 1fr;
		}
		
		.file-selection-grid {
			grid-template-columns: 1fr;
		}
		
		.file-item {
			flex-direction: column;
			gap: 1rem;
			text-align: center;
		}
		
		.file-actions {
			justify-content: center;
		}
		
		.features-grid {
			grid-template-columns: 1fr;
		}
		
		.start-btn {
			font-size: 1.1rem;
			padding: 0.75rem 2rem;
		}
	}
</style>