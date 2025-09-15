import {
	IExecuteFunctions,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
} from 'n8n-workflow';
import { spawn } from 'child_process';

export class NewsHunter implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'News Hunter',
		name: 'newsHunter',
		group: ['transform'],
		version: 1,
		description: 'Read feeds and classify feeds I want.',
		defaults: {
			name: 'News Hunter',
			color: '#772244',
		},
		inputs: ['main'],
		outputs: ['main'],
		properties: [
			// Node properties which the user gets displayed and
			// can change on the node.
			{
				displayName: 'My String',
				name: 'myString',
				type: 'string',
				default: '',
				placeholder: 'Placeholder value',
				description: 'The description text',
			},
		],
	};

	async execute(this: IExecuteFunctions): Promise<INodeExecutionData[][]> {
		const items = this.getInputData();
		const inputData = JSON.stringify(items);

		return new Promise((resolve, reject) => {
			const pythonProcess = spawn('python', ['/agents/main.py', inputData]);

			let result = '';
			pythonProcess.stdout.on('data', (data) => {
				result += data.toString();
			});

			pythonProcess.stderr.on('data', (data) => {
				console.error(`Python stderr: ${data}`);
			});

			pythonProcess.on('close', (code) => {
				if (code !== 0) {
					reject(new Error(`Python script exited with code ${code}`));
				} else {
					try {
						resolve(JSON.parse(result));
					} catch (e) {
						reject(new Error(`Failed to parse Python output: ${result}`));
					}
				}
			});
		});
	}
}
