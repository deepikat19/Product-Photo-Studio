
# Product Photo Studio – Test Report

## 1. Sample Image Testing

Five product categories were selected for testing:

1. Perfume Bottle
2. Shoes
3. Watch
4. Handbag
5. Cosmetic Bottle

## 2. Functional Verification

| Feature | Status |
|---|---|
| Image upload | Tested |
| Background removal | Tested |
| Studio background | Tested |
| Solid colour presets | Tested |
| Shadow ON/OFF | Tested |
| Square aspect ratio | Tested |
| Portrait aspect ratio | Tested |
| Standard resolution | Tested |
| High resolution | Tested |
| Batch upload | Tested |
| ZIP download | Tested |
| Error handling | Tested |
| Product preservation check | Tested |
| Retry mechanism | Tested |
| Cost guard | Tested |

## 3. Automated Testing

Automated tests are implemented using pytest.

Test cases cover:

- Home page loading
- Batch image upload
- Invalid background selection
- Maximum batch size validation
- Retry after temporary failure
- Cost limit rejection
- Partial batch failure

## 4. Cloud Integration Status

- Vertex AI: Pending
- Google Cloud Storage: Pending
- IAM configuration: Documented, not deployed

## 5. Conclusion

The local Product Photo Studio application supports AI-based background removal, customization, batch processing and automated validation.

Cloud integrations remain separate pending tasks.
