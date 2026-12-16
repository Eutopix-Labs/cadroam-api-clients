import type {
	IDataObject,
	IExecuteFunctions,
	IHttpRequestOptions,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
	JsonObject,
} from 'n8n-workflow';
import { NodeApiError, NodeConnectionTypes, NodeOperationError } from 'n8n-workflow';

const BASE_URL = 'https://api.cadroam.com';

const MIME: Record<string, string> = {
	glb: 'model/gltf-binary',
	stl: 'model/stl',
	obj: 'model/obj',
};

export class CadRoam implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'CadRoam',
		name: 'cadRoam',
		icon: { light: 'file:cadroam.svg', dark: 'file:cadroam.dark.svg' },
		group: ['transform'],
		version: [1],
		subtitle: '={{$parameter["operation"]}}',
		description:
			'Convert CAD files (STEP, IGES, DXF, DWG, SAT, SAB, IPT) to GLB, STL, OBJ or measurements',
		defaults: {
			name: 'CadRoam',
		},
		inputs: [NodeConnectionTypes.Main],
		outputs: [NodeConnectionTypes.Main],
		usableAsTool: true,
		credentials: [
			{
				name: 'cadRoamApi',
				required: true,
			},
		],
		properties: [
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				options: [
					{
						name: 'Convert',
						value: 'convert',
						description: 'Convert a CAD file to GLB, STL or OBJ, or measure it',
						action: 'Convert a CAD file',
					},
					{
						name: 'Get Usage',
						value: 'getUsage',
						description: 'Get the plan, quota and conversions remaining for the API key',
						action: 'Get API usage',
					},
				],
				default: 'convert',
			},
			{
				displayName: 'Input Binary Field',
				name: 'binaryPropertyName',
				type: 'string',
				default: 'data',
				required: true,
				displayOptions: { show: { operation: ['convert'] } },
				description:
					'Name of the binary property that holds the CAD file (STEP, IGES, DXF, DWG, SAT, SAB or IPT)',
			},
			{
				displayName: 'Output Format',
				name: 'outputFormat',
				type: 'options',
				options: [
					{ name: 'GLB (3D Model)', value: 'glb' },
					{ name: 'STL (Mesh)', value: 'stl' },
					{ name: 'OBJ (Mesh)', value: 'obj' },
					{ name: 'JSON (Measurements Only)', value: 'json' },
				],
				default: 'glb',
				required: true,
				displayOptions: { show: { operation: ['convert'] } },
				description:
					'JSON returns bounding box, volume, surface area and watertightness instead of a file',
			},
			{
				displayName: 'Output Binary Field',
				name: 'outputPropertyName',
				type: 'string',
				default: 'data',
				required: true,
				displayOptions: {
					show: { operation: ['convert'] },
					hide: { outputFormat: ['json'] },
				},
				description: 'Name of the binary property to put the converted file in',
			},
		],
	};

	async execute(this: IExecuteFunctions): Promise<INodeExecutionData[][]> {
		const items = this.getInputData();
		const returnData: INodeExecutionData[] = [];
		const operation = this.getNodeParameter('operation', 0) as string;

		for (let i = 0; i < items.length; i++) {
			try {
				if (operation === 'getUsage') {
					const usage = (await this.helpers.httpRequestWithAuthentication.call(this, 'cadRoamApi', {
						method: 'GET',
						url: `${BASE_URL}/v1/usage`,
						json: true,
					})) as IDataObject;
					returnData.push({ json: usage, pairedItem: { item: i } });
					continue;
				}

				const binaryPropertyName = this.getNodeParameter('binaryPropertyName', i) as string;
				const outputFormat = this.getNodeParameter('outputFormat', i) as string;
				const binary = items[i].binary?.[binaryPropertyName];
				if (!binary) {
					throw new NodeOperationError(
						this.getNode(),
						`Item has no binary data in property "${binaryPropertyName}"`,
						{ itemIndex: i },
					);
				}
				const fileName = binary.fileName ?? 'model.step';
				const body = await this.helpers.getBinaryDataBuffer(i, binaryPropertyName);

				const options: IHttpRequestOptions = {
					method: 'POST',
					url: `${BASE_URL}/v1/convert`,
					qs: { to: outputFormat, filename: fileName },
					body,
					headers: { 'Content-Type': 'application/octet-stream' },
					returnFullResponse: true,
					json: false,
				};
				if (outputFormat !== 'json') {
					options.encoding = 'arraybuffer';
				}
				const response = (await this.helpers.httpRequestWithAuthentication.call(
					this,
					'cadRoamApi',
					options,
				)) as { body: unknown; headers: Record<string, string> };

				const remaining = response.headers['x-conversions-remaining'];
				const meta: IDataObject = {};
				if (remaining !== undefined) meta.conversionsRemaining = Number(remaining);

				if (outputFormat === 'json') {
					const parsed =
						typeof response.body === 'string'
							? JSON.parse(response.body)
							: (response.body as IDataObject);
					returnData.push({
						json: { ...(parsed as IDataObject), ...meta },
						pairedItem: { item: i },
					});
					continue;
				}

				const outputPropertyName = this.getNodeParameter('outputPropertyName', i) as string;
				const stem = fileName.replace(/\.[^.]+$/, '') || 'model';
				const data = await this.helpers.prepareBinaryData(
					Buffer.from(response.body as ArrayBuffer),
					`${stem}.${outputFormat}`,
					MIME[outputFormat],
				);
				const json: IDataObject = { ...meta };
				const measurements = response.headers['x-measurements'];
				if (measurements) {
					try {
						json.measurements = JSON.parse(measurements);
					} catch {
						// header is advisory; ignore if malformed
					}
				}
				returnData.push({
					json,
					binary: { [outputPropertyName]: data },
					pairedItem: { item: i },
				});
			} catch (error) {
				if (this.continueOnFail()) {
					returnData.push({
						json: { error: (error as Error).message },
						pairedItem: { item: i },
					});
					continue;
				}
				if (error instanceof NodeOperationError) {
					throw new NodeOperationError(this.getNode(), error, { itemIndex: i });
				}
				throw new NodeApiError(this.getNode(), error as JsonObject, { itemIndex: i });
			}
		}
		return [returnData];
	}
}
