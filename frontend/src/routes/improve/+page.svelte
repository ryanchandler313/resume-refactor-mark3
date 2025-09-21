<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	
	interface ImprovementSuggestion {
		option_id: string;
		style: string;
		improved_text: string;
		explanation: string;
		keywords_added: string[];
	}
	
	interface ImprovementOpportunity {
		id: string;
		section: string;
		category: string;
		priority: string;
		impact_percentage: number;
		current_text: string | null;
		issue_description: string;
		suggestions: ImprovementSuggestion[];
		allow_custom: boolean;
		missing_info_note: string | null;
	}
	
	interface GoodMatch {
		category: string;
		title: string;
		description: string;
		details: string[];
		strength_level: string;
	}

	interface ImprovedResume {
		personal_info?: any;
		summary?: {
			current_text: string;
			improvements?: Improvement[];
		};
		experience?: Array<{
			company: string;
			position: string;
			start_date: string;
			end_date?: string;
			location?: string;
			employment_type?: string;
			description?: string;
			achievements?: string[];
			responsibilities?: string[];
			skills_used?: string[];
			improvements?: Improvement[];
		}>;
		skills?: {
			current_skills?: string[];
			improvements?: Improvement[];
		};
		education?: any[];
	}

	interface Improvement {
		id: string;
		field?: string;
		priority: string;
		impact_percentage: number;
		issue_description: string;
		current_text?: string;
		suggestions: ImprovementSuggestion[];
		allow_custom: boolean;
	}

	interface ComparisonData {
		match_score: {
			overall_score: number;
			technical_skills_score: number;
			experience_score: number;
			education_score: number;
			soft_skills_score: number;
			keywords_score: number;
			ats_score: number;
		};
		good_matches: GoodMatch[];
		improved_resume: ImprovedResume;
		estimated_total_improvement: number;
	}
	
	let resumeId = '';
	let jobId = '';
	let comparisonData: ComparisonData | null = null;
	let allImprovements: Improvement[] = [];
	let currentStepIndex = 0;
	let appliedImprovements: { [key: string]: string } = {};
	let customTexts: { [key: string]: string } = {};
	let loading = true;
	let error = '';
	let originalScore = 0;
	let currentScore = 0;
	let improvementProgress = 0;
	
	onMount(() => {
		const urlParams = new URLSearchParams(window.location.search);
		resumeId = urlParams.get('resume') || '';
		jobId = urlParams.get('job') || '';
		
		if (!resumeId || !jobId) {
			error = 'Missing resume or job ID';
			loading = false;
			return;
		}
		
		loadComparisonData();
	});
	
	async function loadComparisonData() {
		try {
			const response = await fetch(`http://localhost:2132/compare/${resumeId}/${jobId}`, {
				method: 'POST'
			});
			
			if (!response.ok) {
				throw new Error('Failed to load comparison data');
			}
			
			const result = await response.json();
			comparisonData = result.comparison;
			originalScore = comparisonData?.match_score.overall_score || 0;
			currentScore = originalScore;
			
			// Extract all improvements from embedded structure
			allImprovements = extractImprovementsFromEmbedded(comparisonData?.improved_resume);
			
			loading = false;
			
			// Debug: Log the raw response
			console.log('Raw backend response:', result);
			console.log('Comparison data:', comparisonData);
			console.log('All improvements extracted:', allImprovements);
		} catch (err) {
			error = 'Failed to load comparison data: ' + err;
			loading = false;
		}
	}

	function extractImprovementsFromEmbedded(improvedResume?: ImprovedResume): Improvement[] {
		const improvements: Improvement[] = [];
		
		if (!improvedResume) return improvements;
		
		// Extract from summary improvements
		if (improvedResume.summary?.improvements) {
			for (const imp of improvedResume.summary.improvements) {
				improvements.push({
					...imp,
					section: 'summary',
					category: 'content_improvement',
					current_text: improvedResume.summary.current_text
				} as any);
			}
		}
		
		// Extract from experience improvements
		if (improvedResume.experience) {
			improvedResume.experience.forEach((exp, expIndex) => {
				if (exp.improvements) {
					for (const imp of exp.improvements) {
						improvements.push({
							...imp,
							section: `experience_${expIndex}`,
							category: 'content_improvement',
							experienceIndex: expIndex,
							experienceCompany: exp.company,
							experiencePosition: exp.position
						} as any);
					}
				}
			});
		}
		
		// Extract from skills improvements
		if (improvedResume.skills?.improvements) {
			for (const imp of improvedResume.skills.improvements) {
				improvements.push({
					...imp,
					section: 'skills',
					category: 'keyword_optimization'
				} as any);
			}
		}
		
		console.log(`🔄 Extracted ${improvements.length} improvements from embedded structure`);
		return improvements;
	}

	function showDebugInfo() {
		const debugData = {
			comparisonData,
			allImprovements,
			allImprovementsLength: allImprovements.length,
			currentStepIndex,
			currentImprovement: allImprovements[currentStepIndex],
			improvedResume: comparisonData?.improved_resume
		};
		
		// Create a new window with the debug information
		const debugWindow = window.open('', '_blank', 'width=800,height=600');
		debugWindow.document.write(`
			<html>
				<head><title>Debug Info</title></head>
				<body>
					<h1>Debug Information</h1>
					<pre style="white-space: pre-wrap; font-family: monospace; font-size: 12px;">
${JSON.stringify(debugData, null, 2)}
					</pre>
				</body>
			</html>
		`);
	}
	
	function selectSuggestion(improvementId: string, optionId: string, text: string) {
		appliedImprovements[improvementId] = text;
		updateProgress();
	}
	
	function selectCustomText(improvementId: string) {
		const customText = customTexts[improvementId];
		if (customText) {
			appliedImprovements[improvementId] = customText;
			updateProgress();
		}
	}
	
	function updateProgress() {
		const totalImprovements = allImprovements.length;
		const appliedCount = Object.keys(appliedImprovements).length;
		improvementProgress = totalImprovements > 0 ? (appliedCount / totalImprovements) * 100 : 0;
		
		// Calculate estimated new score based on applied improvements
		const totalPossibleImprovement = comparisonData?.estimated_total_improvement || 0;
		const currentImprovement = (improvementProgress / 100) * totalPossibleImprovement;
		currentScore = Math.min(100, originalScore + currentImprovement);
	}
	
	function nextStep() {
		if (currentStepIndex < allImprovements.length - 1) {
			currentStepIndex++;
		}
	}
	
	function previousStep() {
		if (currentStepIndex > 0) {
			currentStepIndex--;
		}
	}
	
	function skipStep() {
		nextStep();
	}
	
	async function generateImprovedResume() {
		try {
			const response = await fetch(`http://localhost:2132/generate-improved-resume`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json'
				},
				body: JSON.stringify({
					resume_id: resumeId,
					job_id: jobId,
					applied_improvements: appliedImprovements
				})
			});
			
			if (!response.ok) {
				throw new Error('Failed to generate improved resume');
			}
			
			const result = await response.json();
			goto(`/resume-preview?id=${result.improved_resume_id}`);
		} catch (err) {
			error = 'Failed to generate improved resume: ' + err;
		}
	}
	
	$: currentImprovement = allImprovements[currentStepIndex];
	$: isLastStep = currentStepIndex === allImprovements.length - 1;
	$: hasAppliedCurrentStep = currentImprovement ? appliedImprovements[currentImprovement.id] : false;
</script>

<svelte:head>
	<title>Resume Improvement Wizard</title>
</svelte:head>

{#if loading}
	<div class="loading">
		<h2>Loading improvement analysis...</h2>
		<div class="spinner"></div>
	</div>
{:else if error}
	<div class="error">
		<h2>Error</h2>
		<p>{error}</p>
		<button on:click={() => goto('/')}>Back to Home</button>
	</div>
{:else if comparisonData}
	<div class="improvement-wizard">
		<!-- Progress Header -->
		<div class="progress-header">
			<h1>Resume Improvement Wizard</h1>
			<button class="debug-btn" on:click={showDebugInfo}>🐛 Debug JSON</button>
			<div class="progress-stats">
				<div class="score-improvement">
					<span class="label">Match Score:</span>
					<span class="original-score">{originalScore.toFixed(1)}%</span>
					<span class="arrow">→</span>
					<span class="current-score">{currentScore.toFixed(1)}%</span>
					<span class="improvement">+{(currentScore - originalScore).toFixed(1)}%</span>
				</div>
				<div class="progress-bar">
					<div class="progress-fill" style="width: {improvementProgress}%"></div>
				</div>
				<span class="progress-text">
					{Object.keys(appliedImprovements).length} of {allImprovements.length} improvements applied
				</span>
			</div>
		</div>

		<!-- Good Matches Section -->
		{#if comparisonData.good_matches && comparisonData.good_matches.length > 0}
			<div class="good-matches-section">
				<h2>🎉 What You're Doing Well</h2>
				<p class="section-description">Your resume already has several strong points that align with this job:</p>
				<div class="good-matches-grid">
					{#each comparisonData.good_matches as match}
						<div class="good-match-card strength-{match.strength_level}">
							<h4>{match.title}</h4>
							<p>{match.description}</p>
							<ul class="match-details">
								{#each match.details as detail}
									<li>{detail}</li>
								{/each}
							</ul>
						</div>
					{/each}
				</div>
			</div>
		{/if}

		{#if currentImprovement}
			<div class="improvement-step">
				<!-- Step Header -->
				<div class="step-header">
					<div class="step-number">
						Step {currentStepIndex + 1} of {allImprovements.length}
					</div>
					<div class="step-info">
						<h2>{currentImprovement.section} - {currentImprovement.category}</h2>
						<div class="priority-badge priority-{currentImprovement.priority}">
							{currentImprovement.priority} priority
						</div>
						<div class="impact-badge">
							+{currentImprovement.impact_percentage}% improvement
						</div>
					</div>
				</div>

				<!-- Current Text (if exists) -->
				{#if currentImprovement.current_text}
					<div class="current-text-section">
						<h3>Current Text:</h3>
						<div class="current-text">{currentImprovement.current_text}</div>
					</div>
				{/if}

				<!-- Issue Description -->
				<div class="issue-section">
					<h3>What needs improvement:</h3>
					<p class="issue-description">{currentImprovement.issue_description}</p>
				</div>

				<!-- Suggestions -->
				<div class="suggestions-section">
					<h3>Choose your preferred improvement:</h3>
					<div class="suggestions-grid">
						{#each currentImprovement.suggestions as suggestion}
							<div class="suggestion-card" 
								 class:selected={appliedImprovements[currentImprovement.id] === suggestion.improved_text}
								 on:click={() => selectSuggestion(currentImprovement.id, suggestion.option_id, suggestion.improved_text)}>
								<div class="suggestion-header">
									<span class="option-label">Option {suggestion.option_id}</span>
									<span class="style-badge">{suggestion.style}</span>
								</div>
								<div class="suggestion-text">{suggestion.improved_text}</div>
								<div class="suggestion-explanation">{suggestion.explanation}</div>
								{#if suggestion.keywords_added.length > 0}
									<div class="keywords-added">
										<span class="keywords-label">Keywords added:</span>
										{#each suggestion.keywords_added as keyword}
											<span class="keyword-tag">{keyword}</span>
										{/each}
									</div>
								{/if}
							</div>
						{/each}

						<!-- Custom Option -->
						{#if currentImprovement.allow_custom}
							<div class="custom-option-card">
								<h4>Write your own version:</h4>
								<textarea 
									bind:value={customTexts[currentImprovement.id]}
									placeholder="Enter your custom improvement..."
									rows="3"></textarea>
								<button 
									class="use-custom-btn"
									disabled={!customTexts[currentImprovement.id]}
									on:click={() => selectCustomText(currentImprovement.id)}>
									Use Custom Text
								</button>
							</div>
						{/if}
					</div>
				</div>

				<!-- Missing Info Note -->
				{#if currentImprovement.missing_info_note}
					<div class="missing-info-note">
						<h4>Note:</h4>
						<p>{currentImprovement.missing_info_note}</p>
					</div>
				{/if}

				<!-- Navigation -->
				<div class="step-navigation">
					<button 
						class="nav-btn secondary" 
						disabled={currentStepIndex === 0}
						on:click={previousStep}>
						← Previous
					</button>
					
					<button class="nav-btn secondary" on:click={skipStep}>
						Skip This Step
					</button>
					
					{#if isLastStep}
						<button 
							class="nav-btn primary" 
							on:click={generateImprovedResume}>
							Generate Improved Resume →
						</button>
					{:else}
						<button class="nav-btn primary" on:click={nextStep}>
							Next →
						</button>
					{/if}
				</div>
			</div>
		{/if}

		<!-- Side Panel with Applied Improvements -->
		<div class="applied-improvements-panel">
			<h3>Applied Improvements</h3>
			{#each Object.entries(appliedImprovements) as [improvementId, text]}
				{@const improvement = allImprovements.find(i => i.id === improvementId)}
				{#if improvement}
					<div class="applied-improvement-item">
						<div class="improvement-header">
							<span class="section">{improvement.section}</span>
							<span class="impact">+{improvement.impact_percentage}%</span>
						</div>
						<div class="improvement-text">{text}</div>
					</div>
				{/if}
			{/each}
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
	
	.improvement-wizard {
		display: grid;
		grid-template-columns: 1fr 300px;
		gap: 2rem;
		max-width: 1200px;
		margin: 0 auto;
		padding: 1rem;
	}
	
	.progress-header {
		grid-column: 1 / -1;
		background: #f8f9fa;
		padding: 1.5rem;
		border-radius: 8px;
		margin-bottom: 1rem;
		position: relative;
	}
	
	.debug-btn {
		position: absolute;
		top: 1rem;
		right: 1rem;
		background: #666;
		color: white;
		border: none;
		padding: 0.5rem 1rem;
		border-radius: 4px;
		cursor: pointer;
		font-size: 0.8rem;
	}
	
	.debug-btn:hover {
		background: #555;
	}
	
	.progress-stats {
		display: flex;
		flex-direction: column;
		gap: 1rem;
	}
	
	.score-improvement {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		font-size: 1.1rem;
	}
	
	.original-score {
		color: #666;
	}
	
	.current-score {
		color: #007acc;
		font-weight: bold;
	}
	
	.improvement {
		color: #4caf50;
		font-weight: bold;
	}
	
	.progress-bar {
		width: 100%;
		height: 10px;
		background: #e0e0e0;
		border-radius: 5px;
		overflow: hidden;
	}
	
	.progress-fill {
		height: 100%;
		background: linear-gradient(90deg, #007acc, #4caf50);
		transition: width 0.3s ease;
	}
	
	.step-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		margin-bottom: 1.5rem;
	}
	
	.step-number {
		background: #007acc;
		color: white;
		padding: 0.5rem 1rem;
		border-radius: 20px;
		font-weight: bold;
	}
	
	.step-info h2 {
		margin: 0 0 0.5rem 0;
	}
	
	.priority-badge, .impact-badge {
		display: inline-block;
		padding: 0.25rem 0.5rem;
		border-radius: 12px;
		font-size: 0.8rem;
		font-weight: bold;
		margin-right: 0.5rem;
	}
	
	.priority-high { background: #ffebee; color: #d32f2f; }
	.priority-medium { background: #fff3e0; color: #f57c00; }
	.priority-low { background: #e8f5e8; color: #388e3c; }
	
	.impact-badge {
		background: #e3f2fd;
		color: #1976d2;
	}
	
	.current-text-section, .issue-section, .suggestions-section {
		margin-bottom: 2rem;
	}
	
	.current-text {
		background: #f5f5f5;
		padding: 1rem;
		border-radius: 4px;
		border-left: 4px solid #007acc;
		font-style: italic;
	}
	
	.suggestions-grid {
		display: grid;
		gap: 1rem;
	}
	
	.suggestion-card {
		border: 2px solid #e0e0e0;
		border-radius: 8px;
		padding: 1rem;
		cursor: pointer;
		transition: all 0.2s ease;
	}
	
	.suggestion-card:hover {
		border-color: #007acc;
	}
	
	.suggestion-card.selected {
		border-color: #4caf50;
		background: #f1f8e9;
	}
	
	.suggestion-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 0.5rem;
	}
	
	.option-label {
		font-weight: bold;
		color: #007acc;
	}
	
	.style-badge {
		background: #e0e0e0;
		color: #666;
		padding: 0.2rem 0.5rem;
		border-radius: 10px;
		font-size: 0.7rem;
	}
	
	.suggestion-text {
		font-weight: 500;
		margin-bottom: 0.5rem;
		line-height: 1.4;
	}
	
	.suggestion-explanation {
		color: #666;
		font-size: 0.9rem;
		margin-bottom: 0.5rem;
	}
	
	.keywords-added {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem;
		align-items: center;
	}
	
	.keywords-label {
		font-size: 0.8rem;
		color: #666;
		margin-right: 0.5rem;
	}
	
	.keyword-tag {
		background: #e3f2fd;
		color: #1976d2;
		padding: 0.1rem 0.4rem;
		border-radius: 8px;
		font-size: 0.7rem;
	}
	
	.custom-option-card {
		border: 2px dashed #007acc;
		border-radius: 8px;
		padding: 1rem;
	}
	
	.custom-option-card textarea {
		width: 100%;
		margin: 0.5rem 0;
		padding: 0.5rem;
		border: 1px solid #ddd;
		border-radius: 4px;
		resize: vertical;
	}
	
	.use-custom-btn {
		background: #007acc;
		color: white;
		border: none;
		padding: 0.5rem 1rem;
		border-radius: 4px;
		cursor: pointer;
	}
	
	.use-custom-btn:disabled {
		background: #ccc;
		cursor: not-allowed;
	}
	
	.missing-info-note {
		background: #fff3cd;
		border: 1px solid #ffeaa7;
		padding: 1rem;
		border-radius: 4px;
		margin-bottom: 1rem;
	}
	
	.step-navigation {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		margin-top: 2rem;
		padding-top: 1rem;
		border-top: 1px solid #e0e0e0;
	}
	
	.nav-btn {
		padding: 0.75rem 1.5rem;
		border: none;
		border-radius: 4px;
		cursor: pointer;
		font-weight: bold;
		transition: background-color 0.2s;
	}
	
	.nav-btn.primary {
		background: #007acc;
		color: white;
	}
	
	.nav-btn.primary:hover {
		background: #005f99;
	}
	
	.nav-btn.secondary {
		background: #f5f5f5;
		color: #333;
		border: 1px solid #ddd;
	}
	
	.nav-btn.secondary:hover {
		background: #e0e0e0;
	}
	
	.nav-btn:disabled {
		background: #ccc;
		color: #666;
		cursor: not-allowed;
	}
	
	.applied-improvements-panel {
		background: #f8f9fa;
		padding: 1rem;
		border-radius: 8px;
		height: fit-content;
		position: sticky;
		top: 1rem;
	}
	
	.applied-improvement-item {
		background: white;
		padding: 0.75rem;
		border-radius: 4px;
		margin-bottom: 0.5rem;
		border-left: 3px solid #4caf50;
	}
	
	.improvement-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 0.25rem;
		font-size: 0.8rem;
	}
	
	.improvement-header .section {
		font-weight: bold;
		color: #007acc;
	}
	
	.improvement-header .impact {
		color: #4caf50;
		font-weight: bold;
	}
	
	.improvement-text {
		font-size: 0.9rem;
		line-height: 1.3;
		color: #333;
	}
	
	.good-matches-section {
		background: #f0f8ff;
		padding: 2rem;
		border-radius: 12px;
		margin-bottom: 2rem;
		border-left: 4px solid #4caf50;
		grid-column: 1 / -1;
	}
	
	.good-matches-section h2 {
		color: #2e7d32;
		margin: 0 0 0.5rem 0;
	}
	
	.section-description {
		color: #666;
		margin-bottom: 1.5rem;
		font-size: 1.1rem;
	}
	
	.good-matches-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 1rem;
	}
	
	.good-match-card {
		background: white;
		padding: 1.5rem;
		border-radius: 8px;
		border: 1px solid #e0e0e0;
		box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
	}
	
	.good-match-card.strength-high {
		border-left: 4px solid #4caf50;
		background: #f9fff9;
	}
	
	.good-match-card.strength-medium {
		border-left: 4px solid #ff9800;
		background: #fff8f0;
	}
	
	.good-match-card h4 {
		color: #2e7d32;
		margin: 0 0 0.5rem 0;
		font-size: 1.1rem;
	}
	
	.good-match-card p {
		color: #555;
		margin: 0 0 1rem 0;
		line-height: 1.4;
	}
	
	.match-details {
		margin: 0;
		padding-left: 1rem;
	}
	
	.match-details li {
		color: #666;
		margin-bottom: 0.25rem;
		font-size: 0.95rem;
	}

	@media (max-width: 768px) {
		.improvement-wizard {
			grid-template-columns: 1fr;
		}
		
		.applied-improvements-panel {
			position: static;
		}
		
		.good-matches-grid {
			grid-template-columns: 1fr;
		}
	}
</style>