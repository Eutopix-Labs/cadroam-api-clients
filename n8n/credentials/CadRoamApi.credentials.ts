import type {
	IAuthenticateGeneric,
	Icon,
	ICredentialTestRequest,
	ICredentialType,
	INodeProperties,
} from 'n8n-workflow';

export class CadRoamApi implements ICredentialType {
	name = 'cadRoamApi';

	displayName = 'CadRoam API';

	icon: Icon = { light: 'file:../icons/cadroam.svg', dark: 'file:../icons/cadroam.dark.svg' };

	documentationUrl = 'https://cadroam.com/api/';

	properties: INodeProperties[] = [
		{
			displayName: 'API Key',
			name: 'apiKey',
			type: 'string',
			typeOptions: { password: true },
			default: '',
			required: true,
			description:
				'Starts with crk_live_. Get a free trial key (10 conversions) at https://api.cadroam.com/trial.',
		},
	];

	authenticate: IAuthenticateGeneric = {
		type: 'generic',
		properties: {
			headers: {
				Authorization: '=Bearer {{$credentials.apiKey}}',
			},
		},
	};

	test: ICredentialTestRequest = {
		request: {
			baseURL: 'https://api.cadroam.com',
			url: '/v1/usage',
			method: 'GET',
		},
	};
}
