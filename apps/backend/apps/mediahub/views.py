from rest_framework import generics, parsers
from .models import MediaAsset
from .permissions import IsMediaOperator
from .serializers import MediaAssetSerializer


class MediaUploadView(generics.CreateAPIView):
    queryset = MediaAsset.objects.all()
    serializer_class = MediaAssetSerializer
    permission_classes = [IsMediaOperator]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

