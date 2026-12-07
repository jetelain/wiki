# LLM Model Creation

Models have been uploaded to ollama.com, there's no need to recreate them. This page documents their creation.

## Qwen 3.5 4B

1. Retrieve the [Qwen3.5-4B.txt](models/Qwen3.5-4B/Qwen3.5-4B.txt), [Qwen3.5-4B-128k.txt](models/Qwen3.5-4B/Qwen3.5-4B-128k.txt) and [Qwen3.5-4B-256k.txt](models/Qwen3.5-4B/Qwen3.5-4B-256k.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen3.5-4B-MTP-GGUF/resolve/main/Qwen3.5-4B-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.5-4B-MTP-GGUF/resolve/main/mmproj-BF16.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                            | SHA256                                                           |
|---------------------------------|------------------------------------------------------------------|
| Qwen3.5-4B-UD-Q4_K_XL.gguf      | d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc |
| mmproj-BF16.gguf                | 169ee40fb1e234ff38b2d814eb8633611a54b6f941f11b700d96dec02cb44ddf |

4. Create models with ollama
- `ollama create jetelain/Qwen3.5-4B -f Qwen3.5-4B.txt`

5. Publish the models
- `ollama push jetelain/Qwen3.5-4B`

## Qwen 3.5 9B

1. Retrieve the [Qwen3.5-9B.txt](models/Qwen3.5-9B/Qwen3.5-9B.txt) file

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen3.5-9B-MTP-GGUF/resolve/main/Qwen3.5-9B-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.5-9B-MTP-GGUF/resolve/main/mmproj-BF16.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                            | SHA256                                                           |
|---------------------------------|------------------------------------------------------------------|
| Qwen3.5-9B-UD-Q4_K_XL.gguf      | 362f85a2d7dbc0259e926d5ac33ca0d0f17fd3753496d65bfd2106384c929d3f |
| mmproj-BF16.gguf                | 73c90471c349fec797f3969b59249259318ee3fa855a684da7ef35a46f063a9e |

4. Create the model with ollama
- `ollama create jetelain/Qwen3.5-9B -f Qwen3.5-9B.txt`

5. Publish the model
- `ollama push jetelain/Qwen3.5-9B`

## Qwen 3.6 35B A3B

1. Retrieve the [Qwen3.6-35B-A3B.txt](models/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B.txt), [Qwen3.6-35B-A3B-Code.txt](models/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-Code.txt), [Qwen3.6-35B-A3B-I3.txt](models/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-I3.txt) and [Qwen3.6-35B-A3B-I3-Code.txt](models/Qwen3.6-35B-A3B/Qwen3.6-35B-A3B-I3-Code.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen3.6-35B-A3B-MTP-GGUF/resolve/main/Qwen3.6-35B-A3B-UD-Q8_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.6-35B-A3B-MTP-GGUF/resolve/main/Qwen3.6-35B-A3B-UD-IQ3_S.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.6-35B-A3B-MTP-GGUF/resolve/main/mmproj-BF16.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                            | SHA256                                                           |
|---------------------------------|------------------------------------------------------------------|
| Qwen3.6-35B-A3B-UD-Q8_K_XL.gguf | 6c6b816537abad90b250a0972b345466028d861ddfe316d5f0de31ca6440f781 |
| Qwen3.6-35B-A3B-UD-IQ3_S.gguf   | ab639a7f330f96c47d3e6c2dd2d6445182e7b763e17e6048dc850a71bbc9f27f |
| mmproj-BF16.gguf                | da63cb47a76763c712393f8a017070188a304fa39f8aeea6edc629ed7b975cfa |

4. Create models with ollama
- `ollama create jetelain/Qwen3.6-35B-A3B -f Qwen3.6-35B-A3B.txt`
- `ollama create jetelain/Qwen3.6-35B-A3B:code -f Qwen3.6-35B-A3B-Code.txt`
- `ollama create jetelain/Qwen3.6-35B-A3B:i3 -f Qwen3.6-35B-A3B-I3.txt`
- `ollama create jetelain/Qwen3.6-35B-A3B:i3-code -f Qwen3.6-35B-A3B-I3-Code.txt`

5. Publish the models
- `ollama push jetelain/Qwen3.6-35B-A3B`
- `ollama push jetelain/Qwen3.6-35B-A3B:code`
- `ollama push jetelain/Qwen3.6-35B-A3B:i3`
- `ollama push jetelain/Qwen3.6-35B-A3B:i3-code`

## Gemma 4 26B A4B

1. Retrieve the [Gemma-4-26B-A4B.txt](models/Gemma-4-26B-A4B/Gemma-4-26B-A4B.txt) file

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/main/gemma-4-26B-A4B-it-UD-Q8_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/main/mmproj-BF16.gguf`
- `curl -LO https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/main/mtp-gemma-4-26B-A4B-it.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                               | SHA256                                                           |
|------------------------------------|------------------------------------------------------------------|
| gemma-4-26B-A4B-it-UD-Q8_K_XL.gguf | 50e180d69641e017d7e08a6f602988effde8232ff6bc0231e839636fdcc03d8f |
| mmproj-BF16.gguf                   | 41926ed5f1403cf5add23b0684992805ea6f97253096132e769e65646b8cef9d |
| mtp-gemma-4-26B-A4B-it.gguf        | 6326fb9f5e487aa8dcdd313a091e3c67724cb2a666ec3b7d2895b5b26d93ed1b |


4. Create the model with ollama
- `ollama create jetelain/Gemma-4-26B-A4B -f Gemma-4-26B-A4B.txt`

5. Publish the model
- `ollama push jetelain/Gemma-4-26B-A4B`

## Qwen3.6 27B

1. Retrieve the [Qwen3.6-27B.txt](models/Qwen3.6-27B/Qwen3.6-27B.txt) file

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen3.6-27B-MTP-GGUF/resolve/main/mmproj-BF16.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.6-27B-MTP-GGUF/resolve/main/Qwen3.6-27B-UD-Q4_K_XL.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                               | SHA256                                                           |
|------------------------------------|------------------------------------------------------------------|
| Qwen3.6-27B-UD-Q4_K_XL.gguf        | 4085665ee36d82a672a238a43f0e5643f2f0e39f2d7bd5d373f0ef10ecf53095 |
| mmproj-BF16.gguf                   | 05353347512982ee62317b9d8c89372bc815f4b4043580e7ef3ad411ec1a1cd3 |


4. Create the model with ollama
- `ollama create jetelain/Qwen3.6-27B -f Qwen3.6-27B.txt`

5. Publish the model
- `ollama push jetelain/Qwen3.6-27B`


## Gemma 4 31B

1. Retrieve the [Gemma-4-31B.txt](models/Gemma-4-31B/Gemma-4-31B.txt) file

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/gemma-4-31B-it-GGUF/resolve/main/gemma-4-31B-it-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/gemma-4-31B-it-GGUF/resolve/main/mmproj-BF16.gguf`
- `curl -LO https://huggingface.co/unsloth/gemma-4-31B-it-GGUF/resolve/main/mtp-gemma-4-31B-it.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                               | SHA256                                                           |
|------------------------------------|------------------------------------------------------------------|
| gemma-4-31B-it-UD-Q4_K_XL.gguf     | dd69c1566b0d559f303424e2b00e830837bb6c8b25e5baa08c75f11709bd41db |
| mmproj-BF16.gguf                   | 7a4601b12ec680f706a7e0c7e1f78f579b1db64d485a9e352ee87d4b9daa45e4 |
| mtp-gemma-4-31B-it.gguf            | 5ae8b0117bed601e8924c6305bd5b0585de361d51f0e77091bcb4252cf1f27de |


4. Create the model with ollama
- `ollama create jetelain/Gemma-4-31B -f Gemma-4-31B.txt`

5. Publish the model
- `ollama push jetelain/Gemma-4-31B`

## Qwen3.8 27B

1. Retrieve the [Qwen3.8-27B.txt](models/Qwen3.8-27B/Qwen3.8-27B.txt), [Qwen3.8-27B-Q8.txt](models/Qwen3.8-27B/Qwen3.8-27B-Q8.txt) and [Qwen3.8-27B-I3.txt](models/Qwen3.8-27B/Qwen3.8-27B-I3.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/mmproj-BF16.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/Qwen3.8-27B-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/Qwen3.8-27B-UD-Q8_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/Qwen3.8-27B-UD-IQ3_S.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                               | SHA256                                                           |
|------------------------------------|------------------------------------------------------------------|
| Qwen3.8-27B-UD-Q4_K_XL.gguf        | 2a5f3565f39cf885103da591182c1266da64745737b42b452fd3e675369f1211 |
| Qwen3.8-27B-UD-Q8_K_XL.gguf        | af36ecb6b5db1407953345b746c14ac93f0657dda413910b4348683a2d990377 |
| Qwen3.8-27B-UD-IQ3_S.gguf          | d847e2c1e4aa276e4b7b8e9ad7628050e61e165d49ab995407bc36677a6f3864 |
| mmproj-BF16.gguf                   | 83ee4f4f205fa514161778c41df1ea14144faa0f713510893b63c2395f5c2d53 |


4. Create the model with ollama
- `ollama create jetelain/Qwen3.8-27B -f Qwen3.8-27B.txt`
- `ollama create jetelain/Qwen3.8-27B:q8 -f Qwen3.8-27B-Q8.txt`
- `ollama create jetelain/Qwen3.8-27B:i3 -f Qwen3.8-27B-I3.txt`

5. Publish the model
- `ollama push jetelain/Qwen3.8-27B`
- `ollama push jetelain/Qwen3.8-27B:q8`
- `ollama push jetelain/Qwen3.8-27B:i3`


## Flint

1. Retrieve the [Flint.txt](models/Flint/Flint.txt), [Flint-Q4.txt](models/Flint/Flint-Q4.txt) and [Flint-Q8.txt](models/Flint/Flint-Q8.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/flint-GGUF/resolve/main/flint-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/flint-GGUF/resolve/main/flint-Q8_0.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                        | SHA256                                                           |
|-----------------------------|------------------------------------------------------------------|
| flint-UD-Q4_K_XL.gguf       | 63c2ecc461ca545134b670c660e76fa20f47240f8d39b6510bfd21c4dd6e072f |
| flint-Q8_0.gguf             | 5df42b56859c7b5142228005d7d63c327ec9e34c99c72548016d805309a0d284 |

4. Create the model with ollama
- `ollama create jetelain/Flint -f Flint.txt`
- `ollama create jetelain/Flint:q4 -f Flint-Q4.txt`
- `ollama create jetelain/Flint:q8 -f Flint-Q8.txt`

5. Publish the model
- `ollama push jetelain/Flint`
- `ollama push jetelain/Flint:q4`
- `ollama push jetelain/Flint:q8`


## Ornith 1.5 122B

1. Retrieve the [Ornith-1.5-122b.txt](models/Ornith-1.5/Ornith-1.5-122b.txt) file

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Ornith-1.5-122B-GGUF/resolve/main/UD-Q4_K_XL/Ornith-1.5-122B-UD-Q4_K_XL-00001-of-00003.gguf`
- `curl -LO https://huggingface.co/unsloth/Ornith-1.5-122B-GGUF/resolve/main/UD-Q4_K_XL/Ornith-1.5-122B-UD-Q4_K_XL-00002-of-00003.gguf`
- `curl -LO https://huggingface.co/unsloth/Ornith-1.5-122B-GGUF/resolve/main/UD-Q4_K_XL/Ornith-1.5-122B-UD-Q4_K_XL-00003-of-00003.gguf`
- `curl -LO https://huggingface.co/unsloth/Ornith-1.5-122B-GGUF/resolve/main/mmproj-BF16.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                                           | SHA256                                                           |
|------------------------------------------------|------------------------------------------------------------------|
| Ornith-1.5-122B-UD-Q4_K_XL-00001-of-00003.gguf | 7159d31a6a6ce5528500b490880383844c3c9b21fcdaad94e66c9e65233ff359 |
| Ornith-1.5-122B-UD-Q4_K_XL-00002-of-00003.gguf | e66952128394bb4c75554c7e10a12a8b63dd1c7f049d876a02885a946e30c1c3 |
| Ornith-1.5-122B-UD-Q4_K_XL-00003-of-00003.gguf | 21325ec18a9e3210eeffada0fc327a25a79171918f1d04f8f0a06b61866ac9ba |
| mmproj-BF16.gguf                               | a5ff159216cd31b8f0c034cae37fb875b6480bd96c62433b6a4109f6ed273904 |

4. Create the model with ollama
- `ollama create jetelain/Ornith-1.5-122b -f Ornith-1.5-122b.txt`

5. Publish the model
- `ollama push jetelain/Ornith-1.5-122b`


## Inkling 2 Mini

1. Retrieve the [Inkling-2-Mini.txt](models/Inkling-2-Mini/Inkling-2-Mini.txt), [Inkling-2-Mini-Q4.txt](models/Inkling-2-Mini/Inkling-2-Mini-Q4.txt) and [Inkling-2-Mini-Q8.txt](models/Inkling-2-Mini/Inkling-2-Mini-Q8.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/main/Inkling-2-Mini-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/main/Inkling-2-Mini-UD-Q8_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/main/mmproj-BF16.gguf`
- `curl -LO https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/resolve/main/dspark-Inkling-2-Mini-Q8_0.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                            | SHA256                                                           |
|---------------------------------|------------------------------------------------------------------|
| Inkling-2-Mini-UD-Q4_K_XL.gguf  | e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3 |
| Inkling-2-Mini-UD-Q8_K_XL.gguf  | 2da51788d43a17e1f033bec420fa83ba9cb87ac1f0130dc9135a4d2ed2678b68 |
| mmproj-BF16.gguf                | 2c165c78790e78a3f45a2d1e9e931083e52ee69d45ff2a0dc9c281fdf1a666e7 |
| dspark-Inkling-2-Mini-Q8_0.gguf | 3da00cf7c31bbe5662b3c0d373ecf782d74d32ef43990acc158ce60c2add72e0 |

4. Create the models with ollama
- `ollama create jetelain/Inkling-2-Mini -f Inkling-2-Mini.txt`
- `ollama create jetelain/Inkling-2-Mini:q4 -f Inkling-2-Mini-Q4.txt`
- `ollama create jetelain/Inkling-2-Mini:q8 -f Inkling-2-Mini-Q8.txt`

5. Publish the models
- `ollama push jetelain/Inkling-2-Mini`
- `ollama push jetelain/Inkling-2-Mini:q4`
- `ollama push jetelain/Inkling-2-Mini:q8`


## Qwen 4 35B A3B

1. Retrieve the [Qwen4-35B-A3B.txt](models/Qwen4-35B-A3B/Qwen4-35B-A3B.txt), [Qwen4-35B-A3B-Q4.txt](models/Qwen4-35B-A3B/Qwen4-35B-A3B-Q4.txt) and [Qwen4-35B-A3B-Q8.txt](models/Qwen4-35B-A3B/Qwen4-35B-A3B-Q8.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-Q8_K_XL/Qwen4-35B-A3B-UD-Q8_K_XL-00001-of-00002.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-Q8_K_XL/Qwen4-35B-A3B-UD-Q8_K_XL-00002-of-00002.gguf`
- `curl -LO https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/mmproj-BF16.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                                        | SHA256                                                           |
|---------------------------------------------|------------------------------------------------------------------|
| Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf | c70ce391c1a6bb464837e52c5c5648292cb48b7ab38fb01b2238ed0676b97cb8 |
| Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf | 419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4 |
| Qwen4-35B-A3B-UD-Q8_K_XL-00001-of-00002.gguf | fd55f4db710a8b485d1cbc9fdf251e3e66291c23b97c7215cd97f327687fa9c7 |
| Qwen4-35B-A3B-UD-Q8_K_XL-00002-of-00002.gguf | 537fac733dd303202d4d13e517fd27eb0726b4e6452a45ae6540fa5db067ba0e |
| mmproj-BF16.gguf                            | db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e |

4. Create the models with ollama
- `ollama create jetelain/Qwen4-35B-A3B -f Qwen4-35B-A3B.txt`
- `ollama create jetelain/Qwen4-35B-A3B:q4 -f Qwen4-35B-A3B-Q4.txt`
- `ollama create jetelain/Qwen4-35B-A3B:q8 -f Qwen4-35B-A3B-Q8.txt`

5. Publish the models
- `ollama push jetelain/Qwen4-35B-A3B`
- `ollama push jetelain/Qwen4-35B-A3B:q4`
- `ollama push jetelain/Qwen4-35B-A3B:q8`


## Flint 1.1

1. Retrieve the [Flint-1.1.txt](models/Flint-1.1/Flint-1.1.txt), [Flint-1.1-Q4.txt](models/Flint-1.1/Flint-1.1-Q4.txt) and [Flint-1.1-Q8.txt](models/Flint-1.1/Flint-1.1-Q8.txt) files

2. Download Unsloth gguf files
- `curl -LO https://huggingface.co/unsloth/flint-v1.1-GGUF/resolve/main/flint-v1.1-UD-Q4_K_XL.gguf`
- `curl -LO https://huggingface.co/unsloth/flint-v1.1-GGUF/resolve/main/flint-v1.1-Q8_0.gguf`

3. Verify the gguf files

`sha256sum *.gguf`

| File                        | SHA256                                                           |
|-----------------------------|------------------------------------------------------------------|
| flint-v1.1-UD-Q4_K_XL.gguf  | 22053cd4ac82aeb5b2cef4254e0d729635e0e9741796633788fbb9a06e577d59 |
| flint-v1.1-Q8_0.gguf        | 32f914d5bc3c8762f4fa4b4c3565042350365db79d51e9e523b6fb509ae6684b |

4. Create the models with ollama
- `ollama create jetelain/Flint-1.1 -f Flint-1.1.txt`
- `ollama create jetelain/Flint-1.1:q4 -f Flint-1.1-Q4.txt`
- `ollama create jetelain/Flint-1.1:q8 -f Flint-1.1-Q8.txt`

5. Publish the models
- `ollama push jetelain/Flint-1.1`
- `ollama push jetelain/Flint-1.1:q4`
- `ollama push jetelain/Flint-1.1:q8`
